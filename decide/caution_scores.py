"""Read paired controls, probe the frozen policies and score history swaps."""
import json
import sys
from pathlib import Path
import numpy as np


def compare(folder, contrasts):
    data = json.loads((folder/"scores.json").read_text())
    n = len(data["worlds"])
    draws = np.random.default_rng(2901).integers(n,size=(10000,n))
    weights = np.array([np.bincount(d,minlength=n) for d in draws],float)/n
    result = {}
    for key in data["boards"]["1"]:
        a = np.array([data["boards"][b][key] for b in ("1","2")])
        changes = {}
        for label,(i,j) in contrasts.items():
            paired = a[:,i].mean(1)-a[:,j].mean(1)
            lo,hi = np.quantile(weights @ paired.mean(0),[.025,.975])
            changes[label] = dict(mean=float(paired.mean()),interval=[float(lo),float(hi)],
                                  by_board=paired.mean(1).tolist())
        result[key] = dict(means=a.mean((0,2)).tolist(),by_board=a.mean(2).tolist(),
                           totals=a.sum((0,2)).tolist(),effects=changes)
    return result


def control(folder):
    result = compare(folder,{"scaled-additive":([2],[1]),"scaled-plain":([2],[0]),
                             "additive-plain":([1],[0])})
    counts = sum(np.load(folder/f"limits{b}.npz")["counts"].sum(2) for b in (1,2))
    result["counts"] = counts.tolist()
    (folder/"summary.json").write_text(json.dumps(result,indent=1))
    return result


def adaptive(folder):
    ids = [3,4,5]
    contrasts = {name:(ids,[j]) for j,name in enumerate(("vs_low","vs_mid","vs_high"))}
    contrasts["vs_held"] = (ids,[6,7,8])
    for j in range(3):
        contrasts[f"pair{j}"] = ([j+3],[j+6])
    result = compare(folder,contrasts)
    scores = json.loads((folder/"scores.json").read_text())
    pairs = np.loadtxt(folder/"pairs.csv",delimiter=",")
    valid = pairs[pairs[:,3]==1]
    result["training_low_tie_high"] = np.bincount(1+np.sign(valid[:,7]-valid[:,6]).astype(int)).tolist()
    live = []
    for board in (1,2):
        changes = np.load(folder/f"body{board}.npz")["changes"]
        alive = np.array(scores["boards"][str(board)]["life"])[None]>=np.arange(20,120,20)[:,None,None]
        for j in ids:
            x = changes[:,j][alive[:,j]]
            live.append(dict(board=board,index=j,n=len(x),mix_quantiles=np.quantile(x[:,2],[0,.1,.5,.9,1]).tolist(),
                             held=float(changes[0,j+3,0,2]),outside_hunger=float((x[:,1]>valid[:,5].max()).mean())))
    result["live_policy"] = live
    (folder/"summary.json").write_text(json.dumps(result,indent=1))
    return result


if __name__=="__main__":
    root = Path(__file__).parent/"results/attention_gates"
    folder = Path(sys.argv[2]) if len(sys.argv)>2 else root/sys.argv[1]
    result = {"headroom":control,"adaptive":adaptive}[sys.argv[1]](folder)
    for k in ("points","eaten","caught","starved","life"):
        r = result[k]
        print(k,np.round(r["means"],3))
        for name,v in r["effects"].items():
            if k=="points" or name in ("scaled-additive","vs_held"):
                print(name,np.round([v["mean"],*v["interval"],*v["by_board"]],3))
