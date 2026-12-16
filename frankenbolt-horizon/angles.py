"""Challenge the frozen design with previously unseen relative angles."""
import sys
import json
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from pandora.design_school import TEST, evaluate, mendel, twin


def challenge():
    folder=HERE/"design-school"
    recipe=json.loads((folder/"genome.json").read_bytes())
    original=json.loads((folder/"worlds.json").read_bytes())
    new=twin(mendel.grow(recipe),warm=3,seeds=TEST)
    for old,c in zip(original,new,strict=True):
        assert old["motor"]==c["motor"] and old["drift"][::2]==c["drift"][::2]
        assert all(old["hidden"][i]==c["hidden"][i] for i in [0,1,4,5])
        def unit(v):
            z=complex(*v)
            return z/abs(z)
        angles=[unit(m["u"])/unit(d["h"][0]) for d in c["drift"] for m in c["motor"]]
        assert min(abs(angles[i]-angles[j]) for i in [0,1,4,5] for j in [2,3,6,7])>.75
    arms=dict(selected=(recipe,"full"),cut=(dict(recipe,frame="none",order=0),"full"),
              fixed=(dict(recipe,frame="fixed"),"full"),first=(dict(recipe,order=1),"full"),
              addition=(recipe,"addition"),founder=(mendel.write(recipe["parent"]),"full"))
    return {k:evaluate(r,new,control) for k,(r,control) in arms.items()}


if __name__=="__main__":
    path=HERE/"angles.json"
    values=challenge()
    if "--save" in sys.argv:
        path.write_text(json.dumps(values,indent=2,allow_nan=False))
    else:
        assert json.loads(path.read_bytes())==values
    print({k:v["rmse"] for k,v in values.items()})
