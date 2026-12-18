"""Offline Yin and Yang crosses, closed-loop twin and matched packet controls."""
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from statistics import mean

from mendel import partner_atlas as mendel, voice
from .roam import ROOT, digest, load, save
from .seam_births import core_command, worker

GOAL = "Create new brains with our state of the art"
NAMES = ("spark", "yang")
SEEDS = (2211, 2212, 2213)


def arena(boards, seed, muted=False):
    cmd = core_command("partner_atlas")
    files = ("pandora/partner_link.mjs", "pandora/prism_arena.mjs", "docs/sphero/twin.mjs")
    cmd[2:2] = ["--allow-fs-read="+f for f in files]
    prefix, sep, _ = cmd[-1].partition("for await(const line")
    if not sep:
        raise ValueError("Missing offline worker")
    cmd[-1] = prefix + """
import {trial} from './pandora/partner_link.mjs';
for await(const line of createInterface({input:process.stdin})){
  const q=JSON.parse(line), packets=[[],[]], scores=[[],[]];
  const result=trial((b,s)=>{
    const i=q.boards.indexOf(b), core=grow(b,s);
    return {save:()=>core.save(), sense(p,c){
      packets[i].push(p);
      const out=core.sense(p,{...c,muteChart:q.muted});
      scores[i].push(out.atlas);
      return out;
    }};
  },q.boards,q.seed,true);
  if(attempts)throw Error('Network attempt');
  console.log(JSON.stringify({result,packets,scores}));
}
"""
    query = dict(boards=boards, seed=seed, muted=muted)
    return json.loads(subprocess.check_output(cmd, cwd=ROOT, input=json.dumps(query).encode()))


def replay(core, board, packets, state=None, **cuts):
    with worker(core) as run:
        return run(board, state, packets, eye=bool(board.get("aster")), **cuts)


def control(name, board, packets, scores):
    parent = voice.grow(voice.write(name))
    old = replay("voice_"+name, parent, packets)
    muted = replay("partner_atlas", board, packets, muteChart=True)
    muted["state"].pop("motionAtlas")
    for row in muted["rows"]:
        row.pop("atlas")
    if old != muted:
        raise ValueError(name+" parent mismatch")
    whole = replay("partner_atlas", board, packets)
    head = replay("partner_atlas", board, packets[:90])
    tail = replay("partner_atlas", board, packets[90:], head["state"])
    if (whole["rows"] != head["rows"]+tail["rows"] or whole["state"] != tail["state"]
            or scores != [r["atlas"] for r in whole["rows"]]):
        raise ValueError(name+" restart mismatch")
    return digest(whole["state"])


def test(boards, seed):
    live = arena(boards, seed)
    muted = arena(boards, seed, True)
    record = dict(seed=seed, live=live["result"]["trace"], muted=muted["result"]["trace"])
    for i, name in enumerate(NAMES):
        packets, scores = live["packets"][i], live["scores"][i]
        roots = replay("partner_atlas", boards[i], packets, rootsOnly=True)
        def path(run):
            return [r["row"][i] for r in run["result"]["rows"]]
        a, b = path(live), path(muted)
        def cells(rows):
            return len({tuple(int(x/.04) for x in r["p"]) for r in rows})
        changed = [j for j,(x,y) in enumerate(zip(a,b,strict=True)) if x["cmd"] != y["cmd"]]
        onset = next(j for j,r in enumerate(scores) if r["pressure"] > 0)
        if not changed or changed[0] <= onset:
            raise ValueError("Unexpected motor effect")
        stats = dict(firstPressure=onset, firstChange=changed[0], changed=len(changed),
                     cells=cells(a), mutedCells=cells(b), deep=scores[-1]["deep"],
                     atlas=mean(r["error"] for r in scores[90:]),
                     baseline=mean(r["mean"] for r in scores[90:]),
                     roots=mean(r["atlas"]["error"] for r in roots["rows"][90:]))
        if seed == SEEDS[0]:
            stats["restart"] = control(name, boards[i], packets, scores)
        record[name] = stats
    return record


def study(request, folder, verify=False):
    if request != GOAL:
        raise ValueError("Unexpected partner goal")
    root = Path(folder)
    if not verify:
        root.mkdir(parents=True)
    def record(key, value):
        file = root/(key+".json")
        if verify:
            if load(file) != value:
                raise ValueError("Replay mismatch "+key)
        else:
            save(file, value)
    boards = []
    for name in NAMES:
        genome = mendel.write(name)
        boards.append(mendel.grow(genome))
        record("yin" if name == "spark" else name, genome)
    files = [s.split("=",1)[1] for s in core_command("partner_atlas") if s.startswith("--allow-fs-read=")]
    files += ["pandora/partner_atlas.py","mendel/partner_atlas.py","pandora/partner_link.mjs",
              "pandora/prism_arena.mjs","docs/sphero/twin.mjs","pandora/rings.mjs"]
    record("request", dict(operation="pandora/partner_atlas.py", request=request, hardware=False,
           body="Frankenbolt", seeds=list(SEEDS), steps=180, boards=digest(boards),
           source=digest([(ROOT/f).read_text(encoding="utf-8-sig") for f in sorted(set(files))])))
    with ThreadPoolExecutor(max_workers=3) as pool:
        trials = list(pool.map(lambda seed: test(boards,seed), SEEDS))
    record("trials", trials)
    result = dict(restart=True, parentParity=True, network_attempts=0,
                  missing=["Physical transfer", "Independent replication"])
    for name in NAMES:
        result["yin" if name == "spark" else name] = {
            k:round(mean(t[name][k] for t in trials),8)
            for k in ("changed","cells","mutedCells","atlas","baseline","roots")}
    record("results", result)
    return result


def grow(request, folder):
    return study(request, folder)


def verify(folder):
    return study(GOAL, folder, True)
