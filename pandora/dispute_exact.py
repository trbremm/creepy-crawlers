"""Freeze interpolation at zero, preserving each policy's question budget."""
import copy
import json
import sys
import numpy as np
from .disagreement import ROOT,load,disagreement,quiet,frozen,disconnect,save,summary


def run():
    disconnect()
    outputs = {}
    for group in ("fresh","repeat"):
        primary = json.loads((ROOT/(group+".json")).read_bytes())
        board = disagreement.grow(primary["genome"])
        board["quiet"]["dispute"]["reach"] = 0.  # evaluator intervention
        rows = []
        for record in primary["records"]:
            seed,swap = record["seed"],record["swap"]
            original,c = load(board,seed,swap)
            base = record["arms"]["before"]
            state = original.gate.rng.bit_generator.state
            answer = original.contact @ original.memory[0]
            rr = {}
            for arm in ("conflict","uniform","moved","peak"):
                r = quiet(copy.deepcopy(original),arm,False)
                assert r.counts.tolist()==record["arms"][arm]["counts"]
                ring,good,_ = frozen(r,c,state)
                error = np.mean((r.contact[:,r.rows] @ r.memory[0]-answer)**2,axis=1)
                if arm=="conflict":
                    direct = record["arms"]["anchor"]
                    assert ring.tolist()==direct["ring"] and error.tolist()==direct["error"]
                rr[arm] = dict(drift=float(np.sqrt(np.average(error,weights=r.conflict))),
                    equal=float(np.sqrt(error.mean())),changed=int((ring!=base["ring"]).sum()),
                    lost=int((base["success"]&~good).sum()),both=int(good.sum()),error=error.tolist())
            rows.append(dict(seed=seed,swap=swap,arms=rr))
        outputs[group] = rows
        for arm in rr:
            tests = [r["arms"][arm] for r in rows]
            print(group,arm,*(np.mean([s[k] for s in tests]) for k in ("drift","equal")),
                  *(sum(s[k] for s in tests) for k in ("changed","lost","both")),
                  sum(r["arms"]["conflict"]["drift"] < r["arms"][arm]["drift"] for r in rows))
    return outputs


if __name__=="__main__":
    path = ROOT/"exact.json"
    result = run()
    if "--check" in sys.argv:
        assert json.loads(path.read_bytes())==result
    else:
        save(path,result)
