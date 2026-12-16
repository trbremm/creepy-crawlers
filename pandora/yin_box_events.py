"""Fork the recorded state immediately before selected sensory events."""
import json
import math
import statistics
import sys
from pathlib import Path
from .partner_thump import CORE, genes
from .seam_births import worker
from .roam import load, reconnect
from sphero.roam import encode


def audit(window, previous):
    rows=[json.loads(line) for line in window.open(encoding="utf-8")]
    assert all(r["event"]=="frame" for r in rows[1:])
    frames=rows[1:]
    for r in frames:
        r["intent"].pop("link",None)  # Host delivery receipt appended after sensing.
    times=[r["host_t"]-frames[0]["host_t"] for r in frames]
    packets=[r["sample"] for r in frames]
    board=genes.grow(genes.write("spark"))
    state=reconnect(load(previous)["state"])
    def median(lo,hi):
        return round(statistics.median(p["light"] for t,p in zip(times,packets) if lo<=t<hi),2)
    result=dict(light_medians=[median(a,b) for a,b in [(28,32),(33,40),(42,46)]],events=[])
    start=0
    with worker(CORE) as run:
        for target in [9,24,33,33,42.93,51.07,52.04]:
            i=min(range(len(times)),key=lambda j:abs(times[j]-target))
            mute_interval=i==start
            normal=run(board,state,packets[start:i])
            if normal["rows"]!=[f["intent"] for f in frames[start:i]]:
                raise ValueError("Original intent mismatch")
            start=i
            state=normal["state"]
            tap=target>33
            end=next(j for j in range(i,len(times)) if times[j]>=times[i]+(2 if tap else 8))
            stop=i+1 if tap else end
            alt=run(board,state,packets[i:stop],**({"muteThump":True} if tap or mute_interval else {"eye":True}))
            fork=alt["rows"]
            if stop<end:
                fork+=run(board,alt["state"],packets[stop:end])["rows"]
            r=frames[i]
            assert not tap or r["intent"]["thump"]["hit"]
            delta=[]
            for j,intent in enumerate(fork,i):
                actual=frames[j]
                assert encode(actual["intent"],0,255)[:2]==(actual["motor"],actual["angle"])
                motor,angle,_=encode(intent,0,255)
                if motor and actual["motor"]:
                    delta.append((abs((actual["angle"]-angle+180)%360-180),j))
            peak,j=max(delta)
            v=packets[i]["velocity"]
            result["events"].append(dict(t=round(times[i],3),cut="one pulse" if tap else ("all ear pulses" if mute_interval else "light changes"),
                speed_cm_s=round(100*math.hypot(*v),2),collision=bool(r["events"]),
                ear_score=round(r["intent"]["thump"]["score"],3),
                frames=len(delta),changed=sum(d>0 for d,_ in delta),
                median_degrees=statistics.median(d for d,_ in delta),peak_degrees=peak,peak_at=round(times[j],3),
                actual=frames[j]["angle"],alternative=encode(fork[j-i],0,255)[1]))
        normal=run(board,state,packets[start:])
        if normal["rows"]!=[f["intent"] for f in frames[start:]] or normal["state"]!=load(window.with_suffix(".json"))["state"]:
            raise ValueError("Replay mismatch")
    result["verified_frames"]=len(frames)
    return result


if __name__=="__main__":
    print(json.dumps(audit(*map(Path,sys.argv[1:])),indent=2))
