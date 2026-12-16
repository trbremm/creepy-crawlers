"""Matched replays and a closed neural strip. Run from the repository root."""
import json
import sys
import numpy as np
import torch
from volumes.shelves import ROOT
from . import load, HERE
from .chain import Chain
from .replay import response


def exposed(name, gain):
    p = load(name, gain=gain)
    x = .8+.2*np.cos(np.arange(len(p.xyz))*2*np.pi/len(p.xyz))
    for scale, seconds in [(1,.02),(0,1),(1,.4),(0,1)]:
        p.material.advance(scale*x, seconds)
    return p


def bytes_test():
    sys.path.insert(0, str(ROOT/"agent_shelf/information"))
    from raw_volume import lessons
    s, c, t, a = np.array(list(lessons())).T
    target = np.column_stack((t,a))
    def read(w, seed):
        y = response(w, seed)
        return np.column_stack((y[:,:8].argmax(1),y[:,8:].argmax(1)))
    rows = []
    for model in (11,29,47):
        for gain in (.05,.005):
            p = exposed(f"hive_raw_s{model}", gain)
            for seed in range(109,120):
                base, after = read(p.source, seed), read(p.weights(), seed)
                diff = np.argwhere(after != base)
                rows.append(dict(model=model, gain=gain, seed=seed, lessons=len(s),
                                 before=int((base[s*128+c]!=target).any(1).sum()),
                                 after=int((after[s*128+c]!=target).any(1).sum()),
                                 flips=[[int(i//128),int(i%128),int(k)] for i,k in diff]))
    return rows


def wiring():
    rows = {}
    for name,r in json.loads((HERE/"index.json").read_bytes())["parts"].items():
        if r["drive"] not in ("bc","base"):
            continue
        port = json.loads((ROOT/r["metadata"]).read_bytes()).get("port") or {}
        slots = port.get("slots")
        outputs = port.get("out_slices") or [i for i,k in enumerate(slots or "FPP") if k=="P"]
        p = exposed(name,.05)
        def run(w):
            return response(w, slots=slots, outputs=outputs)
        y = run(p.source)
        assert np.array_equal(y,run(p.weights(True)))
        rows[name] = dict(slots=slots, outputs=outputs, delta=float(abs(y-run(p.weights())).max()))
    return rows


def refine(name):
    x = np.zeros(16)
    x[0] = 1
    def trace(**settings):
        m = load(name, **settings).material
        y = np.array([m.advance(k*x,.01) for k in [1]*40+[0]*100])
        return y
    base = trace()
    fine = trace(step=.0025)
    elastic = trace(plastic=False)
    assert abs(elastic[-1]).max() < 1e-4 and base[-1,0] > .1
    return dict(residual=base[-1,0], elastic=elastic[-1,0],
                neighbour_peak=abs(base[:,1:]).max(),
                space_cut=abs(base-trace(space=False)).max(),
                time_cut=abs(base-trace(time=False)).max(),
                coarse_error=abs(base-fine).max(),
                medium_error=abs(trace(step=.005)-fine).max())


def wave(name, mode):
    chain = Chain(name, plastic=mode!="elastic", gain=.005 if mode=="low" else .05)
    def step(t):
        return chain.step([np.sin(t*np.pi/9),0], bypass=mode=="bypass")[:,0]
    y = [step(t) for t in range(65)]
    state = json.loads(json.dumps(chain.save()))
    tail = [step(t) for t in range(65,100)]
    chain.restore(state)
    assert np.array_equal(tail,[step(t) for t in range(65,100)])
    target = np.sin((np.arange(40,100)[:,None]-np.arange(1,13))*np.pi/9)
    rmse = np.sqrt(np.mean((np.array(y+tail)[40:]-target)**2,axis=0))
    return dict(tail=rmse[-1], passing=int(sum(rmse<.25)),
                peak_rest=max(abs(p.material.rest).max() for p in chain.parts))


if __name__ == "__main__":
    torch.set_num_threads(1)
    names = [f"wave_body_avg_s{i}" for i in (1,2,3)]
    result = dict(refine={n:refine(n) for n in names},
                  wave={n:{k:wave(n,k) for k in ("bypass","elastic","full","low")} for n in names})
    print(result, flush=True)
    result["bytes"] = bytes_test()
    result["wiring"] = wiring()
    (HERE/"comparisons.json").write_text(json.dumps(result, indent=2,allow_nan=False)+"\n")
