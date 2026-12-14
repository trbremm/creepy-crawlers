"""Compare the two learning objectives with identical observations and action options."""
import json
import sys
import numpy as np
from .gate import HERE, fit, gate, episode, episode_data, check, fresh


def load(name):
    return json.loads((HERE/(name+".json")).read_text())


def evaluate(models, candidates, onset, control_seed):
    data = episode_data(onset)
    controls = fresh(control_seed,1024)
    out = {}
    for k,m in models.items():
        w = gate(candidates[k]["level"])
        out[k] = dict(episode=episode(m,w,data),
                      earlier=episode(m,gate(load("gates")[k]["level"]),data),
                      controls=check(m,w,controls))
    return out


if __name__ == "__main__":
    models = load("beliefs")
    if sys.argv[1] == "train":
        out = {k:fit(m,int(k),True) for k,m in models.items()}
    else:
        out = evaluate(models,load("sustained"),20261222,20261223)
    print(json.dumps(out,indent=2))
