"""Read a pair of #98 child records using only the two activity traces."""
import json
from pathlib import Path
import sys
import numpy as np
import diagnose as d


def read(before,after,seed):
    a,b=np.array(json.loads(d.node("read",[before,after])))
    if np.array_equal(a,b):
        raise ValueError("Identical activity. No signed diagnosis available.")
    with np.load(d.ROOT/"weights.npz") as f:
        scores=d.features(a[None],b[None],"activity")@f[str(seed)+"activity"]
    return int(scores[0,:8].argmax()),int(scores[0,8:].argmax())


def describe(j):
    return d.FIELDS[j//2]+(" increase" if j%2 else " decrease")


if __name__=="__main__":
    src,ref,changed,out=sys.argv[1:]
    children={str(c["id"]):c["g"] for c in json.loads(Path(src).read_text())}
    before,after=children[ref],children[changed]
    cause,repair=read(before,after,11)
    print("Seed 11 infers",describe(cause),"and proposes",describe(repair))
    proposed=json.loads(d.node("apply",[after],repair))
    with Path(out).open("x") as f:
        json.dump([dict(id="proposed",g=proposed)],f,indent=1)
