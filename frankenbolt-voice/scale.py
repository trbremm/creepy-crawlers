"""Follow-up reference receptor. Keep the parent and change only the scalar range."""
import json
import math
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from mendel.partners import yin,yang
from pandora.roam import load
from pandora.seam_births import worker

root=Path(__file__).parent


def replay(job):
    seed,i=job
    rows=load(root/f"{seed}.json")
    packets=[]
    previous=None
    for tick in rows:
        k=tick["k"]
        b=tick["row"][i]
        velocity=b["v"]
        prev=previous["v"] if previous else [0,0]
        speed,angle=previous["cmd"] if previous else [0,0]
        ports=dict(velocity=velocity,acceleration=[10*(x-y) for x,y in zip(velocity,prev)],
                   speed=[math.hypot(*velocity)],
                   applied_roll=[f(angle*math.pi/180)*(speed/936) for f in (math.cos,math.sin)])
        if previous and previous["tx"]:
            ports["applied_ir"]=previous["tx"]
        if b["led"]:
            ports["applied_leds"]=b["led"]
        if b["rx"] is not None:
            ports["message"]=[b["rx"]]
        packets.append(dict(t=k/10,velocity=velocity,light=b["light"],ports=ports))
        previous=b
    with worker(("effort","yang")[i]) as run:
        def symbols(scale):
            board=(yin,yang)[i]()
            board["body"]["ports"]["message"]["scale"]=[scale]
            out=run(board,None,packets,eye=bool(i))
            return [x[0]>>5 if any(x[1:]) else None for x in
                    (o["actions"]["ir"] for o in out["rows"])]
        reference=symbols(255)
        scaled=symbols(7)
        for p in packets:
            if "message" in p["ports"]:
                p["ports"]["message"]=[3]
        assert symbols(255)==reference
        return dict(seed=seed,brain=("Spark","Yang")[i],
                    changed=sum(a!=b for a,b in zip(scaled,symbols(7))))


if __name__=="__main__":
    with ThreadPoolExecutor(max_workers=3) as pool:
        results=list(pool.map(replay,[(s,i) for s in range(1701,1707) for i in range(2)]))
    print(json.dumps(results,indent=2))
