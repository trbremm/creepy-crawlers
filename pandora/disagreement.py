"""Compare conflict-driven dreaming against the same sensory generator with its drive changed."""
import copy
import json
import sys
import numpy as np
from volumes.disagreement import DisputeSleeper, DISPUTES, unit
from volumes.dream_pruning import additions
from .dispute_train import ROOT, PATH, FRESH, REPEAT, recipe, disagreement
from .dream_pruning import restore, quiet, disconnect, save, frozen, circle, probe, TOUCH
from .dream_coverage import project

ARMS = ("before","questions","dream","noise",*DISPUTES)


def load(board,seed,swap):
    name = f"{seed}_{swap}_288.npz"
    file = ROOT/"checkpoints"/name
    r,c = restore(board,file,DisputeSleeper)
    with np.load(file,allow_pickle=False) as data:
        if (seed,c["target"]) in REPEAT:
            with np.load(PATH/"checkpoints"/name,allow_pickle=False) as previous:
                for k in previous.files:
                    assert np.array_equal(data[k],previous[k]),(name,k)
        n = int(data["seen"][0])
        assert n==285
        r.settle(data["episodes"][:n])
    return r,c


def pressures(reader):
    history = reader.gate.stationary.copy()
    keys = []
    for angle in (np.arange(12)+.5)*np.pi/6:
        history[1] = (.06*np.cos(angle),.06*np.sin(angle))
        for touch in TOUCH[:2]:
            history[0] = touch
            keys.extend(reader.gate.tissue.key(history,m) for m in reader.gate.motors)
    return np.array(keys)


def run(fresh):
    disconnect()
    card = recipe()
    board = disagreement.grow(card)
    records = []
    for seed,_ in (FRESH if fresh else REPEAT):
        for swap in (0,1):
            original,c = load(board,seed,swap)
            state = original.gate.rng.bit_generator.state
            original_answer = original.contact @ original.memory[0]
            keys = pressures(original)
            q = unit(original.memory[0].T)
            missing = np.sum(project(q,keys)**2)
            result = {}
            for arm in ARMS:
                r = copy.deepcopy(original)
                if arm!="before":
                    r = quiet(r,arm,False)
                    check = quiet(copy.deepcopy(original),arm,True)
                    assert np.array_equal(r.memory,check.memory)
                    assert np.array_equal(r.rows,check.rows) and len(r.rows)==768
                ring,good,margin = frozen(r,c,state)
                if arm=="before":
                    base,first = ring,good
                if not records or margin<1e-10:
                    assert np.array_equal(circle(r,c,state),ring)
                    _,p,_ = probe(r,c,state)
                    assert np.array_equal(good,(p["old"]==2)&(p["recent"]==1))
                error = np.mean((original.contact[:,r.rows] @ r.memory[0]-original_answer)**2,axis=1)
                drift = np.sqrt(np.average(error,weights=original.conflict)) if original.conflict.sum() else None
                stats = dict(changed=int((ring!=base).sum()),lost=int((first&~good).sum()),
                    gained=int((~first&good).sum()),both=int(good.sum()),margin=margin,
                    ring=ring.tolist(),success=good.tolist(),drift=drift,
                    error=error.tolist(),removed=np.setdiff1d(original.rows,r.rows).tolist())
                matrix = q
                if arm in DISPUTES:
                    stats.update(counts=r.counts.tolist(),imagined=r.imagined.tolist())
                    matrix = np.vstack((q,r.extra))
                elif arm in ("noise","dream"):
                    matrix = np.vstack((q,additions(q,r.theta,arm)))
                stats["coverage"] = float(1-np.sum(project(matrix,keys)**2)/missing)
                result[arm] = stats
            records.append(dict(seed=seed,swap=swap,arms=result,
                trace={k:getattr(original,k).tolist() for k in
                      ("address","conflict","peak","visits","partner","eligible")}))
            print(seed,swap,[result[a]["changed"] for a in ARMS],flush=True)
    return dict(genome=card,records=records)


def summary(report):
    print("arm changes lost gained both disputed_drift coverage")
    for arm in ARMS:
        rr = [item["arms"][arm] for item in report["records"]]
        print(arm,*(sum(s[k] for s in rr) for k in ("changed","lost","gained","both")),
              *("%.8f"%np.mean([s[k] for s in rr if s[k] is not None]) for k in ("drift","coverage")))


if __name__=="__main__":
    fresh = "--repeat" not in sys.argv
    path = ROOT/("fresh.json" if fresh else "repeat.json")
    report = run(fresh)
    if "--check" in sys.argv:
        assert json.loads(path.read_bytes())==report
    else:
        save(path,report)
    summary(report)
