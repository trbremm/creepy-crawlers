"""Pandora route for the octet brain in the offline rolling twin."""
from contextlib import contextmanager
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys

from mendel import octets
from volumes.octets import Chain

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "results/2026-12-16/repeated-tissue/genome-256.json"
NODE = ["node", "--permission", "--allow-fs-read=docs/sphero/twin.mjs",
        "--allow-fs-read=pandora/octet_body.mjs", "pandora/octet_body.mjs"]
TICKS, SPLIT = 240, 110
REQUEST = dict(operation="pandora/octet_roll.py", request="Frankenbolt",
               context="I want to put that brain somewhere", body="rolling twin",
               source=SOURCE.relative_to(ROOT).as_posix())


def save(path, data):
    path.write_text(json.dumps(data, allow_nan=False, indent=2), encoding="utf8")


def digest(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True, allow_nan=False).encode()).hexdigest()


@contextmanager
def twin():
    with subprocess.Popen(NODE, cwd=ROOT, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          text=True) as proc:
        def call(**msg):
            print(json.dumps(msg, allow_nan=False), file=proc.stdin, flush=True)
            result = json.loads(proc.stdout.readline())
            if result["attempts"]:
                raise RuntimeError("Twin attempted network access")
            return result
        try:
            yield call
        finally:
            proc.stdin.close()
            if proc.wait(timeout=10):
                raise RuntimeError("Twin failed")


def episode(boards, mode, checkpoint=None):
    chain = Chain(boards)
    drive = boards[-1]["body"]["drive"]
    initial = dict(parameters=dict(rollingDrag=2.4 if mode=="drag" else .24))
    start = 0
    if checkpoint:
        chain.resume(checkpoint["chain"])
        initial.update(start=checkpoint["position"], velocity=checkpoint["velocity"])
        start = checkpoint["tick"]
    rows = []
    saved = None
    with twin() as call:
        obs = call(reset=initial)
        for t in range(start, TICKS):
            sense = obs["velocity"] if mode!="blind" else [0.,0.]
            arrows = chain.step([v/drive for v in sense], cut=16 if mode=="cut" else None)
            intent = [v*drive for v in arrows[-1]]
            command = dict(speed=0. if mode=="motor_off" else min(.65,math.hypot(*intent)),
                           heading=math.atan2(intent[1],intent[0]))
            after = call(command=command)
            rows.append(dict(tick=t+1, before=obs["position"], sensed=sense,
                             fields=arrows, requested=intent, allowed=command,
                             delivered=after["command"], position=after["position"],
                             velocity=after["velocity"]))
            obs = after
            if t+1==SPLIT and mode=="live":
                saved = dict(tick=t+1, chain=chain.snapshot(), position=obs["position"],
                             velocity=obs["velocity"])
    if any((t.rest!=t.original).any() for t in chain.tissues):
        raise ValueError("Unexpected change to resting lengths")
    return rows, saved, digest(chain.snapshot())


def evaluate(boards):
    attempts = []
    def guard(event,args):
        if ((event=="subprocess.Popen" and args[1] not in (NODE, subprocess.list2cmdline(NODE)))
                or event in ("socket.connect","os.system")
                or (event=="import" and args[0] in ("pandora.hive","agent_shelf.dish.words"))):
            attempts.append(event)
            raise RuntimeError(event)
    sys.addaudithook(guard)
    traces, stats = {}, {}
    for mode in ("live","blind","cut","motor_off","drag"):
        rows, state, final = episode(boards,mode)
        if mode=="live":
            checkpoint = json.loads(json.dumps(state))
            suffix,_,end = episode(boards,"live",checkpoint)
            if suffix!=rows[SPLIT:] or end!=final:
                raise ValueError("Restart drift")
        traces[mode] = rows
        first = next((r["tick"] for r,z in zip(rows,traces["live"])
                      if math.dist(r["requested"],z["requested"])>1e-10),None)
        stats[mode] = dict(path_mm=1000*sum(math.dist(r["position"],r["before"]) for r in rows),
                           net_mm=1000*math.dist(rows[-1]["position"],rows[0]["before"]),
                           peak_mm_s=1000*max(math.hypot(*r["velocity"]) for r in rows),
                           intent_diff_tick=first, final=final)
        print(mode,stats[mode]["path_mm"],first,file=sys.stderr,flush=True)
    if attempts or stats["motor_off"]["path_mm"] or not stats["live"]["path_mm"]:
        raise ValueError("Motor or isolation check failed")
    if any(not stats[k]["intent_diff_tick"] for k in ("blind","cut","drag")):
        raise ValueError("Missing sensory or join effect")
    return dict(cases=stats,restart_tick=SPLIT,attempts=attempts,seconds=TICKS*.02,
                volumes=len(boards),board_hash=digest(boards)),traces,checkpoint


def grow(request,folder):
    if request!=REQUEST["request"]:
        raise ValueError("This route is scoped to Frankenbolt")
    path = Path(folder)
    path.mkdir(parents=True,exist_ok=False)
    save(path/"request.json",REQUEST)
    card = json.loads(SOURCE.read_bytes())
    boards = octets.grow(card)
    if len(boards)!=32:
        raise ValueError("Expected 32 volumes")
    save(path/"genome.json",card)
    save(path/"board.json",dict(volume=boards[0], copies=len(boards),delay_ticks=1))
    stats,traces,checkpoint = evaluate(boards)
    save(path/"checkpoint.json",checkpoint)
    for mode,rows in traces.items():
        (path/f"{mode}.jsonl").write_text("".join(json.dumps(r,allow_nan=False)+"\n" for r in rows))
    save(path/"results.json",stats)
    return stats


def verify(folder):
    path = Path(folder)
    def read(name):
        return json.loads((path/(name+".json")).read_bytes())
    if read("request")!=REQUEST or read("genome")!=json.loads(SOURCE.read_bytes()):
        raise ValueError("Wrong provenance")
    boards = octets.grow(read("genome"))
    artifact=read("board")
    if artifact!=dict(volume=boards[0],copies=32,delay_ticks=1) or boards!=[artifact["volume"]]*32:
        raise ValueError("Different compiled chain")
    stats,traces,checkpoint = evaluate([artifact["volume"]]*32)
    if stats!=read("results") or checkpoint!=read("checkpoint"):
        raise ValueError("Changed state or results")
    for mode,rows in traces.items():
        if rows!=list(map(json.loads,(path/f"{mode}.jsonl").read_text().splitlines())):
            raise ValueError(mode)
    return dict(verified="offline twin replay",ticks=TICKS,volumes=len(boards))

