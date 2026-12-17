"""Additional order control. Run python -m pandora.angle_runs PATH."""
from pathlib import Path
import sys
import json
import torch
from mendel import chorus
from pandora.mozart_angles import activity, measure
from volumes.question_angle import contact, grow


def compare(seed):
    board = chorus.grow(chorus.write(points=192, seed=seed, arms=["fixed"], fixed_gains=(.85,)))
    x,y = activity(seed, board, False)
    z,t = activity(seed, board, True)
    x,z = x[:,:192],z[:,:192]
    rng = torch.Generator().manual_seed(seed)
    perm = torch.randperm(len(x),generator=rng)
    w = torch.randn(192,generator=rng,dtype=x.dtype)
    w /= w.norm()
    result = {}
    for i,key in enumerate(("B","C","shuffle")):
        order = perm
        if i < 2:
            sorted_ids = perm[y[perm,i].argsort(stable=True)]
            order = sorted_ids.view(2,-1,8).transpose(0,1).flatten()
            assert not y[order,i].reshape(2,-1).sum(1).any()
        history = x[order]
        a,b = history.chunk(2)
        arms = dict(regional=grow(history), contact=contact(history,w),
                    halves=(history.mean(0),a.mean(0)-b.mean(0)),
                    fixed=(history.mean(0),w))
        result[key] = {k:measure((z-center)@axis,t) for k,(center,axis) in arms.items()}
    print(seed, [d["contact"]["contrast"] for d in result.values()],flush=True)
    return dict(seed=seed, rows=result)


if __name__ == "__main__":
    torch.set_num_threads(1)
    rows = [compare(i) for i in range(251,257)]
    Path(sys.argv[1]).write_text(json.dumps(rows,indent=2)+"\n",encoding="utf8")
