"""Offline diagnostic. Private input, aggregate output. No hardware connections."""
import json
import subprocess
import sys
from pathlib import Path
import numpy as np
from mendel import curious, partner_thump
from sphero.curious_t1 import GAIN
from .roam import ROOT, load

FIELD = """
import {field} from './docs/frankenbolt/tissue.mjs';
let text='';
for await(const s of process.stdin)text+=s;
const {part,activity,inputs,ratio}=JSON.parse(text);
function run(factor){
  let state=activity;
  return inputs.map(v=>{
    const a=v.map(x=>factor*x);
    let r;
    for(let i=0;i<2;i++){
      r=field(part,state,a,[0,0]);
      state=r.next;
    }
    return Math.hypot(...r.arrow);
  });
}
console.log(JSON.stringify([run(1),run(ratio)]));
"""


def place(rows):
    t=np.array([r["host_t"] for r in rows])
    v=np.array([r["sample"]["velocity"] for r in rows])
    angle=np.array([r["angle"] for r in rows])
    ring=np.array([r["intent"]["memory"] for r in rows])
    gaps=np.diff(t)
    dt=np.where(gaps<=.4,gaps,0)
    pos=np.vstack(([0,0],np.cumsum((v[:-1]+v[1:])*dt[:,None]/2,axis=0)))
    # Subsample to roughly one observation per second. Match two later
    # observations to the same anchor, one near and one far.
    ix=np.unique(np.searchsorted(t,np.arange(t[0],t[-1],1)))
    out=[]
    groups=[]
    for i in ix:
        lag=t[ix]-t[i]
        dist=np.linalg.norm(pos[ix]-pos[i],axis=1)
        dv=np.linalg.norm(v[ix]-v[i],axis=1)
        da=abs((angle[ix]-angle[i]+180)%360-180)
        ok=(lag>=15)&(lag<=120)&(dv<=.03)&(da<=30)
        exits=np.maximum.accumulate(dist)>=.15
        near=np.flatnonzero(ok&exits&(dist<=.05))
        far=np.flatnonzero(ok&(dist>=.2))
        if not len(near) or not len(far):
            continue
        a,b=np.meshgrid(near,far)
        delta=abs(lag[a]-lag[b])
        cost=delta/10+abs(dv[a]-dv[b])/.01+abs(da[a]-da[b])/10
        cost[delta>10]=np.inf
        if not np.isfinite(cost).any():
            continue
        k=np.argmin(cost)
        pair=[a.flat[k],b.flat[k]]
        groups.append([i,*ix[pair]])
        out.append([*np.linalg.norm(ring[ix[pair]]-ring[i],axis=1),*dv[pair],*da[pair]])
    result=dict(anchors=len(out),gaps_over_400ms=int(sum(gaps>.4)),
                position_packets=sum("position" in r["sample"]["ports"] for r in rows))
    if out:
        x=np.array(out)
        i,j,k=np.array(groups).T
        def wins(z):
            return int(sum(np.linalg.norm(z[i]-z[j],axis=1)<np.linalg.norm(z[i]-z[k],axis=1)))
        # Retain exactly the same triples. Shift the ring record in time as
        # a diagnostic for autocorrelation and slow drift, not a p-value.
        offsets=np.arange(1,100)*len(ring)//100
        shifted=[wins(np.roll(ring,d,axis=0)) for d in offsets]
        margins=x[:,1]-x[:,0]
        per_return=[float(np.median(margins[j==u])) for u in sorted(set(j))]
        result.update(return_medians=np.round(per_return,5).tolist(),
                      returns_favoring_near=sum(m>0 for m in per_return),
                      return_span_s=round(float(t[j].max()-t[j].min()),2))
        result.update(unique_near=len(set(j)),unique_far=len(set(k)),
                      anchor_minute_counts=np.bincount(((t[i]-t[0])//60).astype(int)).tolist(),
                      triples_with_gap=int(sum(any(gaps[a:max(b,c)]>.4) for a,b,c in groups)),
                      shifted_median=float(np.median(shifted)),
                      shifted_as_good=sum(n>=wins(ring) for n in shifted),
                      velocity_nearer=wins(v))
        result.update(near_closer=int(sum(x[:,0]<x[:,1])),
                      median_near_far=np.median(x,axis=0).round(6).tolist())
    return result


def audit(path,initial):
    rows=[json.loads(line) for line in path.open(encoding="utf-8")]
    if rows[0]["parent"]!=initial["checksum"]:
        raise ValueError("Wrong initial memory")
    board=partner_thump.grow(initial["genome"])
    drive=board["body"]["drive"]
    card=curious.write()
    card["founder"]["drive_mps"]=2*drive
    other=curious.grow(card)["body"]["drive"]
    packets=[r for r in rows if r["event"] in ("frame","late")]
    inputs=[r["intent"]["input"] for r in packets]
    q=dict(part=board["part"],activity=initial["state"]["activity"],inputs=inputs,ratio=other/drive)
    cmd=["node","--permission","--allow-fs-read=docs/frankenbolt/tissue.mjs","--input-type=module","-e",FIELD]
    result=json.loads(subprocess.check_output(cmd,cwd=ROOT,input=json.dumps(q).encode()))
    moving=np.array([r["intent"]["speed"]>0 for r in packets])
    raw=np.array(result)[:,moving]*GAIN
    actual=np.array([r["intent"]["speed"]*GAIN for r in packets])[moving]
    if not np.allclose(raw[0],actual,atol=1e-10,rtol=0):
        raise ValueError("Field mismatch")
    return dict(drive=drive,probe=other,nonzero=int(moving.sum()),samples=len(inputs),
                median_input=float(np.median(np.linalg.norm(inputs,axis=1))),
                motor_p10_p50_p90=np.percentile(raw,[10,50,90],axis=1).T.round(4).tolist(),
                rings=place([r for r in packets if r["event"]=="frame"]))


if __name__=="__main__":
    print(json.dumps(audit(Path(sys.argv[1]),load(Path(sys.argv[2]))),indent=2))
