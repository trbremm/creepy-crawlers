"""Pandora's repeated strip assay. The simulator owns only the strip and the body."""
import gzip
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
GOAL = "Yes! Do it"
MODES = ("live", "single", "keep")
ROUNDS = 30
BREAK = 10
RETURN = 22
MID = 12


def save(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False)+"\n", encoding="utf8")


def crossing(brain, length, seam, side, need, mode):
    import numpy as np
    deficits = np.array([.90,.20] if need == 0 else [.20,.90])
    brain.start()
    events = []
    x = 0
    while x < length:
        slope = side if x < seam else -side
        launch = brain.launch(deficits, slope)
        delivered = int(np.sign(launch["request"][0]))
        if delivered == 0:
            raise RuntimeError("No motion")
        received = min(launch["span"], length-x)
        before = deficits.copy()
        missed = 0
        for pos in range(x,x+received):
            local = side if pos < seam else -side
            change = .035*local*delivered
            deficits -= np.array([change,-change])
            missed += int(change*(1-2*need) < 0)
        feedback = brain.listen(deficits, received, mode)
        events.append(dict(launch, **feedback, start=x, allowed=delivered, delivered=delivered,
                           elapsed=received, wrong=missed, change=(before-deficits).tolist()))
        x += received
    return events


def checkpoint(path, brain, restore):
    import numpy as np
    from volumes.oriented import Tissue
    # At the door, pairing and odometry are reset before the next sensation.
    if restore:
        with np.load(path,allow_pickle=False) as cp:
            brain.rng.bit_generator.state = json.loads(str(cp["rng"]))
            brain.layers = [Tissue(brain.board) for _ in range(int(cp["n"]))]
            brain.tissue = brain.layers[0]
            for i, t in enumerate(brain.layers):
                t.rest[:] = cp[f"r{i}"]
                t.active[:] = cp[f"a{i}"]
    else:
        arrays = {}
        for i,t in enumerate(brain.layers):
            arrays[f"r{i}"] = t.rest
            arrays[f"a{i}"] = t.active
        np.savez(path, n=len(brain.layers), rng=json.dumps(brain.rng.bit_generator.state), **arrays)


def worker(folder, restore):
    blocked = []

    def guard(event,args):
        if event.startswith(("socket.","subprocess.","os.system")):
            blocked.append(event)
            raise RuntimeError(event)
    sys.addaudithook(guard)
    from volumes.grain import Grain
    board = json.loads((folder/"board.json").read_bytes())
    rows = []
    for length in (7,9,11):
        for need in (0,1):
            for side in (-1,1):
                for split in (length//3, 2*length//3):
                    seed = 100*length+10*need+split
                    for mode in MODES:
                        brain = Grain(board,seed)
                        path = folder / f"{seed}-{side}-{mode}.npz"
                        if restore:
                            checkpoint(path,brain,True)
                        runs = []
                        for i in range(MID if restore else 0, ROUNDS):
                            if not restore and i == MID:
                                checkpoint(path,brain,False)
                            seam = split if BREAK <= i < RETURN else length
                            runs.append(crossing(brain,length,seam,side,need,mode))
                        rows.append(dict(length=length,need=need,side=side,split=split,
                                         seed=seed,mode=mode,runs=runs))
    if blocked or any(k.startswith(("agent_shelf","pandora.hive","openai")) for k in sys.modules):
        raise RuntimeError("Hive disconnection failed")
    save(folder/("tail.json" if restore else "all.json"), rows)


def assess(rows):
    report = {}
    for mode in MODES:
        group = [r for r in rows if r["mode"] == mode]
        per_pass = []
        for i in range(ROUNDS):
            runs = [r["runs"][i] for r in group]
            per_pass.append(dict(listens=sum(map(len,runs)),
                                 wrong=sum(e["wrong"] for run in runs for e in run),
                                 whole=sum(len(run)==1 for run in runs),
                                 first=[run[0]["span"] for run in runs]))
        report[mode] = per_pass
    return report


def run(folder, verify):
    from mendel import oriented
    parent = ROOT/"frankenbolt-horizon/fine"
    card = json.loads((parent/"genome.json").read_bytes())
    board = oriented.grow(card)
    if board != json.loads((parent/"board.json").read_bytes()):
        raise ValueError("Founder differs")
    request = dict(request=GOAL, operation="pandora/grain.py", body="isolated simulated T1 strip",
                   accepted="A successful sequence of small predictions could gradually become one remembered, larger prediction. When that larger prediction fails, it could unfold into smaller steps again.",
                   gaps=["learned join rule", "learned motor transduction", "physical transfer"])
    with tempfile.TemporaryDirectory() as name:
        temp = Path(name)
        save(temp/"board.json",board)
        for part in ("all","tail"):
            subprocess.run([sys.executable,"-B","-m","pandora.grain",name,part],cwd=ROOT,check=True)
        rows = json.loads((temp/"all.json").read_bytes())
        tails = json.loads((temp/"tail.json").read_bytes())
        for original,tail in zip(rows,tails,strict=True):
            if dict(original,runs=original["runs"][MID:]) != tail:
                raise RuntimeError("Restart mismatch")
        scores = assess(rows)
        for key,value in (("request",request),("genome",card),("board",board),("results",scores)):
            path = folder/(key+".json")
            if verify:
                if json.loads(path.read_bytes()) != value:
                    raise ValueError(path)
            else:
                save(path,value)
        archive = folder/"traces.json.gz"
        if verify:
            if json.loads(gzip.decompress(archive.read_bytes())) != rows:
                raise ValueError(archive)
        else:
            archive.write_bytes(gzip.compress(json.dumps(rows,allow_nan=False).encode(),mtime=0))
        return dict(replayed=verify, restarts=len(rows), whole=scores["live"][BREAK-1]["whole"])


def grow(request, folder):
    if request != GOAL:
        raise ValueError(GOAL)
    p = Path(folder)
    p.mkdir(parents=True,exist_ok=False)
    return run(p,False)


def verify(folder):
    return run(Path(folder),True)


if __name__ == "__main__":
    worker(Path(sys.argv[1]),sys.argv[2]=="tail")
