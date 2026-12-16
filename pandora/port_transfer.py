"""Hold all readers fixed, change the common third event and precision."""
import json
from pathlib import Path
import numpy as np
from .continuous_port import setup, develop, recipe, path, PlasticPort, increments


def audit(folder,seed):
    checkpoint = json.loads((folder/f"masked-{seed}.json").read_bytes())
    t,m,h=setup(seed)
    board,_=develop(recipe(seed))
    rng=np.random.default_rng(4113)
    result={}
    trials=rng.uniform(.1,.27,(8,2))
    for label,third in dict(original=(-.12,-.12),rotated=(.12,-.12),quiet=(0.,0.)).items():
        rows=[]
        for a,b in trials.tolist():
            events=[[([a,0],.1)]*6,[([0,b],.1)]*6]
            for order in (events,events[::-1]):
                frames=path(board,order,4,80,True,third)
                p=PlasticPort(t,m)
                for rot in increments(p.geometry,frames,close=False):
                    p.compose(rot)
                for x in frames:
                    p.fibre.visit(x)
                rows.append(dict(final=frames[-1],turn=p.contact("turn"),opposed=p.contact("opposed")))
        result[label]={}
        for key in rows[0]:
            cp=checkpoint[key]
            x=np.stack([r[key] for r in rows])
            counts=[]
            for contact in (x,x.round(6),x.round(4)):
                states=m.cells(m.bend(contact,np.zeros(len(contact)))[0],h)[0]
                z=(states-cp["center"])@cp["weights"]
                counts.append(int(np.sum((z>0)==np.tile([True,False],len(x)//2))))
            result[label][key]=dict(correct=counts,max_pressure=float(np.max(abs(x))))
        print(seed,label,[v["correct"] for v in result[label].values()],flush=True)
    return result


if __name__=="__main__":
    import sys
    folder=Path(sys.argv[1])
    for seed in range(1,4):
        row=audit(folder,seed)
        with (folder/f"third-{seed}.json").open("x") as f:
            json.dump(row,f,allow_nan=False)
