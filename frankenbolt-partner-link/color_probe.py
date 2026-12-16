"""Replay the exact packets with neutral LED values at the original times."""
import json
import math
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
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
        def commands():
            out=run((yin,yang)[i](),None,packets,eye=bool(i))
            return [[min(20,round(o["speed"]*936)),round(math.degrees(o["heading"]))] for o in out["rows"]]
        baseline=commands()
        if baseline!=[r["row"][i]["cmd"] for r in rows]:
            raise ValueError("Unmodified packet replay differs")
        for p in packets:
            if "applied_leds" in p["ports"]:
                p["ports"]["applied_leds"]=[16,16,16,0,0,16] if i else [16]*6
        changed=[n for n,(a,b) in enumerate(zip(baseline,commands())) if a!=b]
        return dict(seed=seed,brain=("Spark","Yang")[i],changed=len(changed),first=next(iter(changed),None))


if __name__=="__main__":
    with ThreadPoolExecutor(max_workers=3) as pool:
        results=list(pool.map(replay,[(s,i) for s in range(1601,1607) for i in range(2)]))
    print(json.dumps(results,indent=2))
