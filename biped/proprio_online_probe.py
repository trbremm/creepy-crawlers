"""Online local output-link tuning against known normalized rate inputs.

This is an isolated scalar reference attached to a frozen point-cloud relay,
not a point-cloud realization of the adaptive rule or a live-body test.
"""
import json,sys
from pathlib import Path
import numpy as np
import torch
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'library'))
import fieldpart as FP

torch.set_num_threads(1)
TRAIN=(0.,-.25,.25,-.15,.15,-.05,.05)
EXAM=(-.275,-.175,-.075,.075,.175,.275)


class Relay:
 def __init__(self,seed,density,placement):
  self.strip=FP.CloudStrip([None,FP.load(f'frelay_L1H3_s{seed}'),None],density,np.random.default_rng(placement))
  self.h=self.strip.zeros(1)
 @torch.no_grad()
 def step(self,x):
  f=torch.zeros(1,2,2); f[0,0,0]=x
  self.h,a=self.strip.step(self.h,f)
  return float(a[0,1,0])


def run(seed,density,placement):
 relay=Relay(seed,density,placement); gain=1.; records=[]
 def block(x,scale,learn,label):
  nonlocal gain
  for t in range(20):
   raw=relay.step(x)*scale
   if learn and t>=15 and abs(x)>=.05:
    gain=float(np.clip(gain+1.0*raw*(x-gain*raw),.2,2.0))
   if t==19: records.append(dict(phase=label,input=x,raw=raw,gain=gain,corrected=raw*gain))
 def training(scale,label):
  for _ in range(4):
   for x in TRAIN: block(x,scale,True,label)
 def exam(scale,label):
  for x in EXAM: block(x,scale,False,label)
 training(1.,'learn'); exam(1.,'freeze')
 exam(.75,'change_before'); training(.75,'relearn'); exam(.75,'change_after')
 # A separate intact continuation uses the same learned gain and relay state.
 # Save and restore state so the changed arm cannot contaminate it.
 return dict(seed=seed,density=density,placement=placement,records=records)


def intact(seed,density,placement):
 relay=Relay(seed,density,placement); gain=1.
 def cycle(learn):
  nonlocal gain
  for x in TRAIN:
   for t in range(20):
    raw=relay.step(x)
    if learn and t>=15 and abs(x)>=.05: gain=float(np.clip(gain+raw*(x-gain*raw),.2,2.))
 def score():
  out=[]
  for x in EXAM:
   for _ in range(20): raw=relay.step(x)
   out.append(abs(gain*raw-x))
  return max(out)
 for _ in range(4): cycle(True)
 before=score()
 for _ in range(4): cycle(True)
 return dict(before=before,after=score())


def main():
 rows=[]
 for seed in (1,2,3):
  for density in (.5,1.,2.,3.):
   for placement in (11,29,47):
    row=run(seed,density,placement); row['intact']=intact(seed,density,placement); rows.append(row)
    print(seed,density,placement,flush=True)
 for density in (.5,1.,2.,3.):
  group=[r for r in rows if r['density']==density]
  def maxerr(r,phase,key): return max(abs(v[key]-v['input']) for v in r['records'] if v['phase']==phase)
  print('density',density,'initial pass',sum(maxerr(r,'freeze','corrected')<.1 for r in group),'/9',
        'change improves',sum(maxerr(r,'change_after','corrected')<maxerr(r,'change_before','corrected') for r in group),'/9',
        'max initial',max(maxerr(r,'freeze','corrected') for r in group),
        'intact max increase',max(r['intact']['after']-r['intact']['before'] for r in group),flush=True)
 out=Path(__file__).parent/'results/proprio_online_20261211.json'
 with out.open('x',encoding='utf-8') as f: json.dump(dict(train=TRAIN,exam=EXAM,rows=rows),f,indent=2)

if __name__=='__main__': main()
