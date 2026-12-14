"""Paired bootstrap. The resampling unit is the world, with both bodies and all swaps."""
import json
from pathlib import Path
import sys
import numpy as np

CONTRASTS = {"B-A":[-1,1,0,0],"D-C":[0,0,-1,1],"C-A":[-1,0,1,0],"D-B":[0,-1,0,1],
             "flee":[-.5,.5,-.5,.5],"rest":[-.5,-.5,.5,.5],"interaction":[1,-1,-1,1],
             "D-A":[-1,0,0,1],"flee_minus_rest":[0,1,-1,0]}


def summarize(data):
    n = len(data["worlds"])
    assert list(data["arms"]) == list("ABCD") and sorted(data["boards"]) == ["1","2"]
    rng = np.random.default_rng(2901)
    draws = rng.integers(n,size=(10000,n))
    weights = np.array([np.bincount(d,minlength=n) for d in draws],float)/n
    summary = {}
    for key in data["boards"]["1"]:
        values = np.array([data["boards"][b][key] for b in ("1","2")])
        assert values.shape == (2,4,n)
        effects = {}
        for label,coeff in CONTRASTS.items():
            paired = np.einsum("baw,a->bw",values,coeff)
            mean = paired.mean(0)
            lo,hi = np.quantile(weights @ mean,[.025,.975])
            effects[label] = dict(mean=float(mean.mean()),interval=[float(lo),float(hi)],
                                  by_body=paired.mean(1).tolist(),
                                  higher_equal_lower=[int(f(paired,0).sum()) for f in (np.greater,np.equal,np.less)])
        summary[key] = dict(totals=values.sum((0,2)).tolist(),means=values.mean((0,2)).tolist(),
                            by_body=values.mean(2).tolist(),effects=effects)
    return summary


if __name__=="__main__":
    folder = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent/"results/attention_gates/transplant"
    summary = summarize(json.loads((folder/"scores.json").read_text()))
    (folder/"summary.json").write_text(json.dumps(summary,indent=1))
    for k,s in summary.items():
        print(k,np.round(s["means"],3),s["totals"])
        for name,e in s["effects"].items():
            if k=="points" or name in ("flee","rest"):
                print(name,np.round([e["mean"],*e["interval"],*e["by_body"]],3),e["higher_equal_lower"])
