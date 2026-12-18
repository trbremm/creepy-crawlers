"""Generate and independently grade the regional Comet presets."""
import json
from pathlib import Path
import sys
import numpy as np
from davinci.wing_regions import regions
from .artist_pair import ROOT,save
from .duet import oracle
from .wing_genome import measured

HOME=ROOT/"escher/butterfly"


def reference(plate,r,mode):
    jobs=plate["jobs"]
    rows=[np.array(j["channels"],dtype=float) for j in jobs]
    for name,key in zip(("upper","lower"),r["modes"][mode],strict=True):
        p=r["parts"][name]
        recipe=p["recipes"][key]
        for i in p["jobs"]:
            rows[i]=oracle(rows[i],jobs[i]["recipe"]["route"],recipe)
        ids=p["samples"]
        rows[-1][ids]=oracle(rows[-1][ids],recipe["route"],recipe)
    return measured(plate,rows)


if __name__=="__main__":
    out=Path(sys.argv[1])
    out.mkdir(exist_ok=True,parents=True)
    plate=json.loads((HOME/"plate.json").read_bytes())
    r=save(out/"regions.json",regions(plate))
    refs={key:reference(plate,r,key) for key in r["modes"]}
    for key in ("xy","pressure"):
        base=np.array(plate["xy"] if key=="xy" else [s[1] for s in plate["jobs"][-1]["channels"]])
        diff={k:np.array(v[key])-base for k,v in refs.items()}
        assert not np.any((abs(diff["upper"])>1e-10)&(abs(diff["lower"])>1e-10))
        np.testing.assert_allclose(diff["upper"]+diff["lower"],diff["split"],atol=1e-10)
        print(key,{k:int(np.sum(np.max(abs(v.reshape(len(v),-1)),axis=1)>1e-10)) for k,v in diff.items()})
    print({k:len(p["samples"]) for k,p in r["parts"].items()})
    save(out/"region-reference.json",refs)
