"""Independent geometry check on the unseen inputs to the inspection port."""
import json
import sys
import numpy as np
from .dream_pruning import (dream_pruning, DIR, OUT, PATH, FRESH, NEW, FOUNDERS,
    unit, additions, DREAMS, TOUCH, disconnect, restore, DreamSleeper, save)


def project(matrix, keys):
    _,s,v = np.linalg.svd(matrix,full_matrices=False)
    span = v[s>s[0]*1e-12]
    return keys - (keys @ span.T) @ span


def run():
    disconnect()
    parent = json.loads((DIR/"results.json").read_bytes())["genome"]
    board = dream_pruning.grow(dream_pruning.write(parent))
    results = []
    for case in NEW+FOUNDERS+FRESH:
        seed,target = case
        folder = PATH if case in NEW else DIR if case in FRESH else OUT
        for swap in (0,1):
            r,_ = restore(board,folder/"checkpoints"/f"{seed}_{swap}_288.npz",DreamSleeper)
            q = unit(r.memory[0].T)
            history = r.gate.stationary.copy()
            keys = []
            for angle in (np.arange(12)+.5)*np.pi/6:
                history[1] = (.06*np.cos(angle),.06*np.sin(angle))
                for touch in TOUCH[:2]:
                    history[0] = touch
                    keys.extend(r.gate.tissue.key(history,m) for m in r.gate.motors)
            keys = np.array(keys)
            base = np.sum(project(q,keys)**2)
            result = dict(seed=seed,swap=swap,fresh=case in NEW,missing=float(base/len(keys)))
            for arm in DREAMS:
                augmented = np.vstack((q,additions(q,r.theta,arm)))
                result[arm] = float(1-np.sum(project(augmented,keys)**2)/base)
            assert abs(result["linear"])<1e-10
            results.append(result)
    return results


if __name__=="__main__":
    results = run()
    path = PATH/"coverage.json"
    if "--check" in sys.argv:
        assert json.loads(path.read_bytes())==results
    else:
        save(path,results)
    for fresh in (True,False):
        rows = [r for r in results if r["fresh"]==fresh]
        print(fresh,{k:round(np.mean([r[k] for r in rows]).item(),7) for k in ("missing",*DREAMS)})
