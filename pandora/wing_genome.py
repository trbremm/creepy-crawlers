"""Apply a single rendering gain at a time to the same frozen wing."""
from pathlib import Path
import json
import sys
import numpy as np
from davinci.wing_graph import compile_wing
from mendel.artist_pair import render
from .artist_pair import offline, save, ROOT, SEEDS
from .duet import oracle
from escher.ink_modes import blocks,transform

MODES={"base":{},"contour":{"contour":0},"material":{"material":1.55},"texture":{"texture":0},
       "jagged":{"contour":2},"light":{"material":.55},"grain":{"texture":1.6}}


def measured(plate,rows):
    xy=np.array(plate["xy"],dtype=float)
    for job,output in zip(plate["jobs"][:-1],rows[:-1],strict=True):
        xy[job["vertices"],job["axis"]]+=np.array(output)[:,0]-np.array(job["channels"])[:,0]
    return dict(xy=xy.tolist(),pressure=np.array(rows[-1])[:,1].tolist())


def replay(plate,seed):
    saved=json.loads((ROOT/f"escher/duet/{seed}-contacts.json").read_bytes())
    jobs=[]
    for gains in MODES.values():
        for j in plate["jobs"]:
            p=render(j["recipe"]["route"],**gains)
            jobs.append(dict(saved=saved,cut=dict(power=True),painting=dict(channels=j["channels"],recipe=p)))
    result=offline(seed,jobs)
    n=len(plate["jobs"])
    assert offline(seed,jobs[:n])==result[:n]
    err=0
    for j,y in zip(jobs,result,strict=True):
        p=j["painting"]
        target=oracle(p["channels"],p["recipe"]["route"],p["recipe"])
        err=max(err,float(np.max(abs(target-y))))
    assert err<1e-10
    frames={key:measured(plate,result[i*n:(i+1)*n]) for i,key in enumerate(MODES)}
    base=frames["base"]
    def bands(p):
        c=transform([p])[0]
        return [c[0],np.array([c[m] for a,m,b in blocks(len(c)) if b-a>4]),
                np.array([c[m] for a,m,b in blocks(len(c)) if b-a<=4])]
    before=bands(base["pressure"])
    stats={}
    for name,f in frames.items():
        d=np.linalg.norm(np.array(f["xy"])-plate["xy"],axis=1)
        assert np.max(d[plate["pins"]])==0
        assert bool(max(d)>1e-9)==("contour" in MODES[name])
        after=bands(f["pressure"])
        for i,k in enumerate(("material","coarse","texture")):
            np.testing.assert_allclose(after[i],before[i]*MODES[name].get(k,1),atol=1e-10,rtol=0)
        stats[name]=dict(moved=int(sum(d>1e-9)),maxShift=float(max(d)),mean=float(np.mean(f["pressure"])),
                         fine=float(np.linalg.norm(after[2])/np.sqrt(len(f["pressure"]))))
    print(seed,err,stats["contour"],stats["grain"],flush=True)
    return frames,dict(maxError=err,measures=stats)


if __name__=="__main__":
    out=Path(sys.argv[1])
    out.mkdir(exist_ok=True,parents=True)
    rows=json.loads((ROOT/"escher/wings/specimens.json").read_bytes())["Comet"]
    plate=save(out/"plate.json",dict(compile_wing(rows),modes=MODES))
    reports={}
    for seed in SEEDS:
        frames,reports[seed]=replay(plate,seed)
        if seed==11:
            save(out/"reference.json",frames)
    save(out/"scores.json",reports)
