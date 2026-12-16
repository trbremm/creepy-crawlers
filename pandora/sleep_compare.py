"""Owner request 'Run it yourself' following the five-way sleep proposal."""
import json
import sys
import numpy as np
from mendel import sleep_cycle
from volumes.sleep_cycle import Sleeper, QUIET
from volumes.glands import Glands
from .sleep_train import ROOT, OUT, FOUNDERS, disconnect, board_checked
from .reinforcers import TOUCH
from .recurrence import background
from .grain import save

ARMS = ("before","wake",*QUIET)


def restore(board, file, reader=Sleeper):
    with np.load(file,allow_pickle=False) as cp:
        c = json.loads(str(cp["course"]))
        g = Glands(board,c["seed"]+1100)
        g.rng.bit_generator.state = json.loads(str(cp["rng"]))
        g.stationary[:] = cp["stationary"]
        r = reader(g,board["quiet"])
        for name in r.state:
            setattr(r,name,cp[name])
    return r,c


def quiet(r,arm,restart):
    r.begin(arm)
    for i in range(r.law["steps"]):
        if restart and i==24:
            # Reload every field used during quiet into a new reader.
            from io import BytesIO
            buf = BytesIO()
            names = ["rows","tick",*r.state]
            if hasattr(r,"targets"):
                names.extend(["targets","patterns"])
            np.savez(buf,**{k:getattr(r,k) for k in names})
            buf.seek(0)
            r = type(r)(r.gate,r.law)
            with np.load(buf,allow_pickle=False) as cp:
                for k in names:
                    setattr(r,k,cp[k] if k!="tick" else int(cp[k]))
        r.step()
    r.finish()
    return r


def probe(r,c,state):
    needs = np.array([.9,.2] if c["target"]==0 else [.2,.9])
    x = background(c["target"])[0]
    useful = (c["seed"]%2)^c["swap"]
    pairs, predictions, raw = {}, [], {}
    for name,pads in (("old",(.9*x,.004)),("recent",(-x,0.)),("novel",(0.,.06))):
        r.sense(pads)
        columns = []
        for j in (useful,1-useful):
            r.gate.rng.bit_generator.state = state
            columns.append([r.ask(TOUCH[j],needs)[1] for _ in range(32)])
            history = r.gate.stationary.copy()
            history[0],history[1] = TOUCH[j],pads
            for m in r.gate.motors:
                predictions.append(r.gate.tissue.key(history,m) @ r.memory[0])
        raw[name] = columns
        a,b = np.array(columns)>0
        pairs[name] = 2*a.astype(int)+b
    old,recent = pairs["old"]==2,pairs["recent"]==1
    return dict(old=int(old.sum()),recent=int(recent.sum()),both=int((old&recent).sum()),
                rows=len(r.rows),requests=raw),pairs,np.array(predictions)


def run(late=False):
    disconnect()
    base, _ = board_checked()
    card = sleep_cycle.write(json.loads((ROOT/"frankenbolt-return/result/genome.json").read_bytes()))
    board = sleep_cycle.grow(card)
    assert {k:v for k,v in board.items() if k!="quiet"}==base
    records = []
    for seed,_ in FOUNDERS:
        for swap in (0,1):
            folder = OUT/"checkpoints"
            prefix = folder/f"{seed}_{swap}_{288 if late else 240}.npz"
            original,c = restore(board,prefix)
            state = original.gate.rng.bit_generator.state
            results = {}
            for arm in ARMS:
                if late and arm=='wake':
                    continue
                r,_ = restore(board,folder/f"{seed}_{swap}_288.npz" if arm=="wake" else prefix)
                if arm in QUIET:
                    r = quiet(r,arm,False)
                    restarted = quiet(restore(board,prefix)[0],arm,True)
                    assert np.array_equal(r.memory,restarted.memory)
                    assert np.array_equal(r.rows,restarted.rows)
                stats,pairs,forecast = probe(r,c,state)
                if arm=="before":
                    baseline,prior = pairs,forecast
                stats["novel_change"] = int((pairs["novel"]!=baseline["novel"]).sum())
                stats["drift"] = float(np.sqrt(np.mean((forecast-prior)**2)))
                stats["old_flip"] = int((pairs["old"]!=baseline["old"]).sum())
                stats["recent_flip"] = int((pairs["recent"]!=baseline["recent"]).sum())
                results[arm] = stats
            records.append(dict(seed=seed,swap=swap,arms=results))
    return dict(genome=card,records=records)


def summary(report):
    for group in (report["records"],report["records"][:8],report["records"][8:]):
        print(len(group),"histories. Old recent both novel_changes drift")
        for arm in group[0]['arms']:
            rr = [item["arms"][arm] for item in group]
            print(arm,*(sum(s[k] for s in rr) for k in ("old","recent","both","novel_change")),
                  "%.7f"%np.mean([s["drift"] for s in rr]))
    for item in report["records"]:
        print(item["seed"],item["swap"],*[item["arms"][a]["both"] for a in item['arms']])


if __name__=="__main__":
    late = '--late' in sys.argv
    report = run(late)
    path = OUT/("late.json" if late else "results.json")
    if "--check" in sys.argv:
        assert json.loads(path.read_bytes())==report
    else:
        save(path,report)
    summary(report)
