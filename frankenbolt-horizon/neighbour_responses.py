"""Regenerate actual paired descendant vectors, separately from their grades."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from pandora.designer import physical,recall,HOME,read

def make():
    data={}
    for key,seeds,warm in (("train",range(8001,8033),2),("fresh",range(45801,45813),3)):
        raw=np.empty((len(seeds),6,7,2,4,2))
        data[key]=physical(list(seeds),warm,raw)
        data[key+"_vectors"]=raw
        if key=="train":
            np.testing.assert_allclose(data[key],read(HOME/"designers/development.json"),atol=1e-10)
        print(key,flush=True)
    raw=np.empty((3,5,4,7,30,2,2))
    data["memory"],data["changed"]=recall(raw)
    data["memory_vectors"]=raw
    for k in ("memory","changed"):
        np.testing.assert_allclose(data[k],read(HOME/"designers/exams.json")[k],atol=1e-10)
    return data

if __name__=="__main__":
    path=HOME/"neighbour-responses.npz"
    data=make()
    if "--save" in sys.argv:
        with path.open("xb") as f:
            np.savez_compressed(f,**data)
    else:
        with np.load(path) as old:
            for k,v in data.items():
                np.testing.assert_allclose(old[k],v,rtol=0,atol=1e-12)
