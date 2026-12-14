"""Change only the learned switching probability on paired sensory histories."""
import json
import sys
import numpy as np
from .belief import fit, confidence
from .sustained import load
from .questions import fresh, plans, trial, summarize
from .tracking import worlds
from .gate import Policy, gate


def transfer(model, hazard, inputs):
    cmd, other, spare, change, side = inputs
    a = cmd[:,0]
    m = dict(model, hazard=hazard)
    idx = np.arange(len(a))[:,None], change[:,None]+np.arange(41)
    row = np.arange(len(a))
    def old(mode):
        _, _, views = trial(model, inputs, mode, "random")
        return confidence(m,a,views[side,row])[idx]
    switched = old("switch")
    kept = old("keep")
    return dict(hazard=hazard, old_mean8=float(switched[:,:8].mean()),
                keep_mean8=float(kept[:,:8].mean()), keep_reports32=int(sum(kept[:,31]>=.9)),
                old_reports8=int(sum(switched[:,7]>=.9)),
                first_trial=switched[0,:10].tolist())


def consumer(m,level,inputs):
    gain = plans(m)
    runs = {mode:trial(m,inputs,mode,"learned",gain,controller=Policy(gate(level)))
            for mode in ("keep","switch","cut")}
    out = summarize(inputs,runs)
    i = np.arange(len(inputs[-1]))[:,None],inputs[-2][:,None]+np.arange(31,41)
    cut = runs["cut"][0][i]
    out["cut_same_unique10"] = int((np.isin(cut[:,0],[1,2]) & (cut == cut[:,:1]).all(1)).sum())
    return out


if __name__ == "__main__":
    models = load("beliefs")
    if sys.argv[1] == "train":
        out = {k:{name:fit(int(k),rate) for name,rate in (("slow",.005),("fast",.04))}
               for k in models}
    else:
        extra = load("timing_weights")
        new = fresh(20261224)
        original = worlds()
        out = {}
        for k,m in models.items():
            level = load("sustained")[k]["level"]
            out[k] = {name:transfer(m,w["hazard"],new)
                      for name,w in dict(extra[k],original=m).items()}
            out[k]["matched"] = consumer(m,level,original)
            out[k]["fresh"] = consumer(m,level,new)
    print(json.dumps(out,indent=2))
