"""Physical moving-biped trajectory replay with noisy delayed port calibration."""
import json,math
from pathlib import Path
import numpy as np
import torch
import mujoco
from spatial_body import SpatialBody
from proprio_plastic_probe import PlasticRelay

torch.set_num_threads(1)
DT=.02


def physical(seed):
 b=SpatialBody(); b.model.opt.gravity[:]=0
 b.model.geom_contype[:]=0; b.model.geom_conaffinity[:]=0
 rng=np.random.default_rng(seed); phase=rng.uniform(-.3,.3); out=[]
 for i in range(400):
  t=i*DT
  # Prescribed independent body motion; the adaptive map has no motor authority.
  for sub in range(10):
   now=t+sub*.002
   b.drive({'spine_upper_yaw': 2.0*math.sin(1.7*now+phase),
            'spine_lower_roll': .3*math.sin(.9*now+.2),
            'spine_lower_pitch': .3*math.cos(.7*now+.1)})
   b.step()
  sense=b.velocities()['spine_upper_yaw']/4.
  out.append(float(sense))
 return np.asarray(out)


@torch.no_grad()
def run(seed,bodyseed,strategy,values):
 relay=PlasticRelay(seed,1.,11); rng=np.random.default_rng(90000+bodyseed)
 noise=rng.normal(0,.003,len(values)); out=[]
 for t,original in enumerate(values):
  x=float(np.clip(original,-.8,.8)); scale=1. if t<200 else .75
  f=torch.zeros(1,2,2); f[0,0,0]=x
  relay.h,a=relay.strip.step(relay.h,f)
  c=relay.h[0,relay.selected]*relay.rd*scale
  raw=float(c.sum()); y=float((c*(1+torch.tanh(relay.s))).sum())
  target=float(np.clip(values[t-1],-.8,.8)) if t else 0.
  permitted=(strategy=='adaptive' or (strategy=='freeze' and t<200))
  if permitted and t>0 and abs(target)>=.05:
   error=target+noise[t]-y
   relay.s=torch.clamp(relay.s+len(relay.rd)*error*c,-1.4,1.4)
  out.append(dict(t=round(t*DT,3),input=x,target=target,raw=raw,output=y,scale=scale))
 return dict(seed=seed,bodyseed=bodyseed,strategy=strategy,clipped=int((abs(values)>.8).sum()),trace=out)


def metric(row,start,end):
 q=[v for v in row['trace'] if start<=v['t']<end]
 return float(np.sqrt(np.mean([(x['output']-x['target'])**2 for x in q])))


def main():
 rows=[]
 for bodyseed in (11,29,47):
  trace=physical(bodyseed)
  for seed in (1,2,3):
   for strategy in ('none','adaptive','freeze'):
    rows.append(run(seed,bodyseed,strategy,trace))
   print('body',bodyseed,'part',seed,'range',round(float(trace.min()),3),round(float(trace.max()),3),flush=True)
 for strategy in ('none','adaptive','freeze'):
  q=[r for r in rows if r['strategy']==strategy]
  print(strategy,'pre mean/max',round(float(np.mean([metric(r,2,4) for r in q])),4),round(max(metric(r,2,4) for r in q),4),
        'post mean/max',round(float(np.mean([metric(r,6,8) for r in q])),4),round(max(metric(r,6,8) for r in q),4),
        'clip',max(r['clipped'] for r in q),flush=True)
 out=Path(__file__).parent/'results/proprio_moving_20261211.json'
 with out.open('x',encoding='utf-8') as f: json.dump(dict(dt=DT,rows=rows),f,indent=2)

if __name__=='__main__': main()
