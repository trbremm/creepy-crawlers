"""Online proposal feedback with held-out exam measurements outside the loop."""
import hashlib
from itertools import combinations
import sys
import numpy as np
from volumes.horizon_surprise import Explorer
from .horizon_imagine import archive, dna, load
from .horizon_imagine_run import measurements
from .horizon_transfer import OUT, read, save


def digest(net):
    return hashlib.sha256(net.rest.tobytes()).hexdigest()


def checkpoint(task,stage,net,verify):
    path = OUT/f"surprise-{task}-{stage}.npz"
    if not verify:
        with path.open("xb") as f:
            np.savez_compressed(f,rest=net.rest)
    with np.load(path) as f:
        np.testing.assert_array_equal(f["rest"],net.rest)
        return f["rest"]


def run(task,verify=False,replay=False):
    spec = read(OUT/"imagine-frozen.json")
    board = dna.grow(spec["recipe"])
    grid = archive(task)
    changes = (grid[:,:,1:]-grid[:,:,:1]).mean(axis=0)
    _,m,k,_ = grid.shape
    subsets = list(combinations(range(1,m),3))
    def copy(rest):
        return Explorer(board,k-1,rest)
    frozen = copy(load(task,board,k-1).rest)
    assert digest(frozen)==spec["training"][task]["digest"]
    live,shift = copy(frozen.rest),copy(frozen.rest)
    old = np.array(read(OUT/("imagine-scores-"+task+".json")))
    name = "surprise-stream-"+task
    if replay:
        verify = True
        stream = read(OUT/(name+".json"))
        # Replay new decisions using only the actual six measurements per world.
        allowed = {}
        for n,row in enumerate(stream["rows"][12:]):
            for i,j,v in row["seen"]:
                allowed[n,i,j] = np.array(v)
        assert len(allowed)==72
        measure = lambda n,i,j: allowed[n,i,j]
    else:
        measure = measurements(task,read(OUT/("surprise-worlds-"+task+".json")))

    rows = []
    for t in range(24):
        n = t%12
        if t==12:
            stored = checkpoint(task,"warm",live,verify)
            warm,live = copy(stored),copy(stored)
        if t in (6,18):
            live = copy(live.rest)
            shift = copy(shift.rest)
        def trial(i,j):
            return old[n,i,j] if t<12 else measure(n,i,j)
        seen = {(i,0):trial(i,0) for i in (0,*subsets[n%len(subsets)])}
        i,_ = min(seen,key=lambda c:(seen[c].mean(),c))
        first = 1+n%(k-1)
        seen[i,first] = trial(i,first)
        base = np.array([seen[i,0],seen[0,0]])
        options = [(j,s) for j in range(1,k) if j!=first for s in ((0,1) if i else (1,))]
        models = dict(live=live,frozen=frozen,rotated=shift)
        if t>=12:
            models["stopped"] = warm
        predictions = {}
        for label,model in models.items():
            predictions[label] = np.array([base[s]+model.imagine(i,base,j)[s] for j,s in options])
        predictions["historical"] = np.array([base[s]+changes[(i,0)[s],j-1] for j,s in options])
        picks = {label:int(np.argmin(pred.mean(axis=1))) for label,pred in predictions.items()}
        fixed = (5 if first!=5 else 6,0 if i else 1) if task=="motion" else (1 if first!=1 else 2,1)
        picks["fixed"] = options.index(fixed)
        idx = picks["live"]
        edit,side = options[idx]
        chosen = ((i,0)[side],edit)
        assert chosen not in seen and len(seen)==5
        # The selected measurement is the only feedback call after commitment.
        actual = seen[chosen] = trial(*chosen)
        surprise = actual-predictions["live"][idx]
        before = base+live.imagine(i,base,edit)
        np.testing.assert_array_equal(before[side],predictions["live"][idx])
        live.correct(i,base,edit,side,surprise)
        shift.correct(i,base,edit%(k-1)+1,side,surprise)
        after = base+live.imagine(i,base,edit)
        leak = float(abs((after-before)[1-side]).max())
        assert leak < 1e-10 and not live.active.any()
        assert np.linalg.norm(actual-after[side])<=np.linalg.norm(surprise)+1e-10
        rows.append(dict(material=i,options=[list(c) for c in options],
                         seen=[[a,b,v.tolist()] for (a,b),v in seen.items()],
                         predictions={s:p.tolist() for s,p in predictions.items()},picks=picks,
                         surprise=surprise.tolist(),after=after[side].tolist(),leak=leak,
                         digest=digest(live)))
    checkpoint(task,"final",live,verify)
    if not replay:
        assert measure.cache_info().misses==72
    save(name,dict(rows=rows,rule=(OUT/"SURPRISE-PREDICTION.md").read_text()),verify)
    print(task,"stream verified" if verify else "stream complete",flush=True)
    if replay:
        return
    # Neither the remaining alternatives nor the 12 exams enter the explorer.
    scores = np.empty((24,m,k,2))
    for i,j in np.ndindex(m,k):
        for n in range(24):
            scores[n,i,j] = measure(n,i,j)
    save("surprise-scores-"+task,scores.tolist(),verify)


if __name__=="__main__":
    run(sys.argv[1],"--verify" in sys.argv,"--replay" in sys.argv)
