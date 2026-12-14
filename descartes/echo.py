"""A second screen starts replaying the live channel at a hidden time."""
import json
import numpy as np
from .questions import plans, trial, fresh, HERE


def measure(inputs, calls, actions, base):
    change, side = inputs[-2:]
    idx = np.arange(len(side))[:,None], change[:,None]+np.arange(41)
    cells = calls[idx]
    direct = cells == (side[:,None]+1)
    return dict(correct32=int(direct[:,31].sum()), stable10=int(direct[:,31:].all(1).sum()),
                both32=int((cells[:,31]==3).sum()),
                wrong32=int((cells[:,31]==2-side).sum()),
                changed=float((actions[idx]!=base[idx]).mean()),
                first="".join(".LR?"[i] for i in cells[0]))


def comparison(model, inputs, lag, gain):
    results = {}
    replay = None
    for policy in ("active","random","interrupt","yoked"):
        calls, a, _ = trial(model, inputs, "keep", policy, gain, replay, lag)
        if policy == "active":
            base = a
        if policy == "interrupt":
            replay = np.roll(a,1,axis=0)
        results[policy] = measure(inputs,calls,a,base)
        if lag == 0:
            # The first 32 samples contain different prior histories.
            assert results[policy]["wrong32"] == 0
    return results


if __name__ == "__main__":
    models = json.loads((HERE / "beliefs.json").read_text())
    data = fresh(20261218,256)
    print(json.dumps({k:{lag:comparison(m,data,lag,plans(m)) for lag in (0,1,2,3,4,8)}
                      for k,m in models.items()},indent=2))
