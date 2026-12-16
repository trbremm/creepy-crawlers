"""Free release of a trained T1 and three genetically specified siblings."""
import json
import math
import random
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from statistics import median

from mendel import seams, seam_inheritance
from sphero.roam import encode
from .births import birth, inputs
from .roam import ROOT, digest, load
from .seam_births import worker

GOAL = "Try passing the learned spring signs through Mendel to a newborn and see if it retains the preference when free to roll."
ARMS = ("donor", "copy", "reset", "shuffle")
STEPS = 150
SPLIT = 75


def bearing(x, y):
    return -math.degrees(math.atan2(y, x)) % 360


def gap(a, b):
    return abs((a-b+180) % 360-180)


def train(run, board, prior):
    a = math.radians(prior["push"])
    v = [round(.05*math.cos(a), 14), round(-.05*math.sin(a), 14)]
    result = run(board, birth(board, 0), inputs(0, 20)+inputs(20, 40, v)+inputs(60, 1200))
    state = result["state"]
    signs = state["seams"]["sign"]
    if [i for i, s in enumerate(signs) if s < 0] != prior["reversed"]:
        raise ValueError("donor signs changed")
    if gap(-math.degrees(result["rows"][-1]["heading"]), prior["late"]) > 1e-8:
        raise ValueError("donor command changed")
    return state


def roll(board, initial, prefix=()):
    # Reconstitute the deterministic twin from delivered commands only.
    with worker("seam_inheritance") as brain, subprocess.Popen(
        ["node", "--permission", "--allow-fs-read=pandora/birth_twin.mjs",
         "--allow-fs-read=docs/sphero/twin.mjs", "pandora/birth_twin.mjs"],
        cwd=ROOT, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True
    ) as sim:
        def body(**request):
            print(json.dumps(request, allow_nan=False), file=sim.stdin, flush=True)
            return json.loads(sim.stdout.readline())[0]

        obs = body(reset=1)
        for previous in prefix:
            obs = body(commands=[previous["delivered"]])
            if obs["position"] != previous["position"]:
                raise ValueError("world replay mismatch")
        start = round(initial["time"]*10)+1 if initial else 0
        rows = []
        checkpoint = None
        for i in range(len(prefix), STEPS):
            sample = inputs(start+len(rows), 1, obs["velocity"])
            result = brain(None if rows else board, None if rows else initial, sample)
            state = result["state"]
            intent = result["rows"][0]
            motor, angle, cmd = encode(intent, 0)
            obs = body(commands=[cmd])
            rows.append(dict(velocity=sample[0]["velocity"], input=intent["input"],
                             activity=intent["activity"], speed=intent["speed"],
                             heading=-math.degrees(intent["heading"]) % 360,
                             allowed=[motor, angle], delivered=cmd, position=obs["position"],
                             flips=state["seams"]["count"]))
            if i+1 == SPLIT:
                checkpoint = state
        sim.stdin.close()
    if sim.returncode:
        raise RuntimeError("twin failed")
    return rows, checkpoint, state


def trial(prior):
    base = seams.grow(seams.write())
    with worker() as run:
        donor = train(run, base, prior)
    signs = donor["seams"]["sign"]
    shuffled = signs.copy()
    random.Random(16122026+prior["push"]).shuffle(shuffled)
    arms = {}
    for name, vector in zip(ARMS, (None, signs, [1]*len(signs), shuffled), strict=True):
        gene = seam_inheritance.write(vector) if vector else None
        board = seam_inheritance.grow(gene) if gene else base
        initial = None if gene else donor
        rows, checkpoint, end = roll(board, initial)
        tail, _, resumed = roll(board, checkpoint, rows[:SPLIT])
        if tail != rows[SPLIT:] or resumed != end:
            raise ValueError((prior["push"], name, "restart mismatch"))
        arms[name] = dict(gene=gene, trace=digest(rows), end=digest(end), restart=True,
                          first=next(i for i, r in enumerate(rows) if r["allowed"][0]),
                          initial_flips=initial["seams"]["count"] if initial else 0,
                          final_signs=end["seams"]["sign"], rows=rows)
    return dict(push=prior["push"], arms=arms)


def experiment():
    prior = [r for r in load(ROOT/"frankenbolt-dents/transfer.json") if r["rings"]]
    if [r["push"] for r in prior] != list(range(0, 360, 15)):
        raise ValueError("incomplete reference")
    with ThreadPoolExecutor(max_workers=4) as pool:
        return list(pool.map(trial, prior))


def summarize(records):
    report = {}
    for name in ARMS:
        pairs = [(r["arms"]["donor"], r["arms"][name]) for r in records]
        def first(arm):
            return arm["rows"][arm["first"]]["heading"]
        errors = [gap(first(d), first(a)) for d, a in pairs]
        report[name] = dict(first_median=median(errors), first_max=max(errors))
        for tick in (1, 10, 30, 50, 100, 150):
            measures = []
            for d, a in pairs:
                row = a["rows"][tick-1]
                target = d["rows"][tick-1]
                x, y = [v-2 for v in row["position"]]
                if not math.hypot(x, y):
                    raise ValueError("undefined displacement bearing")
                measures.append(dict(
                    net_deg=gap(bearing(x, y), first(d)), net_mm=1000*math.hypot(x, y),
                    separation_mm=1000*math.dist(row["position"], target["position"]),
                    flips=row["flips"]-a["initial_flips"],
                    command_deg=gap(row["heading"], first(d)) if row["allowed"][0] else None,
                    paired_deg=gap(row["heading"], target["heading"])
                    if row["allowed"][0] and target["allowed"][0] else None))
            stats = {k: median(v) if (v := [m[k] for m in measures if m[k] is not None])
                     else None for k in measures[0]}
            stats["moving"] = sum(m["command_deg"] is not None for m in measures)
            report[name][str(tick)] = stats
    return report


def artifacts():
    records = experiment()
    report = summarize(records)
    for record in records:
        for arm in record["arms"].values():
            rows = arm["rows"]
            arm["rows"] = [dict(tick=t, **rows[t-1]) for t in (1, 10, 30, 50, 75, 100, 150)]
    return {"request.json": dict(request=GOAL, operation="pandora/seam_inheritance.py",
                                 founder=seams.write(), steps=STEPS, restart_tick=SPLIT),
            "trials.json": records, "summary.json": report}


def grow(request, folder):
    if request != GOAL:
        raise ValueError(GOAL)
    p = Path(folder)
    p.mkdir(parents=True, exist_ok=False)
    files = artifacts()
    for name, obj in files.items():
        (p/name).write_text(json.dumps(obj, allow_nan=False, indent=None if name=="trials.json" else 2)
                            + "\n", encoding="utf8")
    return files["summary.json"]


def verify(folder):
    files = artifacts()
    for name, expected in files.items():
        if digest(load(Path(folder)/name)) != digest(expected):
            raise ValueError("replay mismatch in "+name)
    return files["summary.json"]
