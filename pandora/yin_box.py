"""Retrospective box analysis. Use measured motion for approach direction."""
import json
import sys
from pathlib import Path
import numpy as np


def audit(path):
    with path.open(encoding="utf-8") as f:
        rows=[json.loads(line) for line in f]
    frames=[r for r in rows if r["event"]=="frame"]
    t=np.array([r["host_t"] for r in frames])
    v=np.array([r["sample"]["velocity"] for r in frames])
    ring=np.array([r["intent"]["memory"] for r in frames])
    gaps=np.diff(t)
    dt=np.where(gaps<=.4,gaps,0)
    steps=(v[1:]+v[:-1])*dt[:,None]/2
    pos=np.vstack(([0,0],steps.cumsum(axis=0)))
    speed=np.linalg.norm(v,axis=1)
    moving=speed>.01
    ix=np.flatnonzero(moving)
    pairs=[]
    near_count=0
    returns=set()
    far_available=0
    for i in ix:
        d=np.linalg.norm(pos-pos[i],axis=1)
        opposite=(v@v[i])<=-.5*speed*speed[i]
        near=np.flatnonzero(moving&opposite&(t-t[i]>=5)&(d<=.05)&(np.maximum.accumulate(d)>=.15))
        near_count+=len(near)
        returns.update(near)
        possible=moving&(t-t[i]>=5)&(d>=.15)
        far_available+=sum(int(np.any(possible&(abs(t-t[j])<=10))) for j in near)
        for j in near:
            dv=np.linalg.norm(v-v[j],axis=1)
            far=np.flatnonzero(moving&(t-t[i]>=5)&(d>=.15)&(abs(t-t[j])<=10)&(dv<=.03))
            if not len(far):
                continue
            k=far[np.argmin(dv[far]/.03+abs(t[far]-t[j])/10)]
            pairs.append((i,j,k))
            break
    active=[r for r in frames if r["mode"]=="open"]
    return dict(duration_s=round(t[-1]-active[0]["host_t"],2),frames=len(frames),
                late=sum(r["event"]=="late" for r in rows),gaps=int(sum(gaps>.4)),
                distance_cm=round(100*np.linalg.norm(steps,axis=1).sum(),2),
                span_cm=(100*np.ptp(pos,axis=0)).round(2).tolist(),
                motor_median=float(np.median([r["motor"] for r in active])),
                motor_peak=max(r["motor"] for r in active),
                collisions=sum(e["event"]=="collision_detected" for r in frames for e in r["events"]),
                hits=sum(r["intent"]["thump"]["hit"] for r in frames),
                moving=len(ix),candidate_pairs=near_count,matched=len(pairs),
                distinct_candidate_samples=len(returns),pairs_with_distant_sample=far_available,
                unique_returns=len({j for i,j,k in pairs}),unique_controls=len({k for i,j,k in pairs}),
                nearer=sum(int(np.linalg.norm(ring[i]-ring[j])<np.linalg.norm(ring[i]-ring[k]))
                           for i,j,k in pairs),final_mode=frames[-1]["mode"],final_motor=frames[-1]["motor"])


if __name__=="__main__":
    print(json.dumps(audit(Path(sys.argv[1])),indent=2))
