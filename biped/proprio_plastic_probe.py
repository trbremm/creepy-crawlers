"""Per-readout-link plasticity in a frozen field relay, with known-rate error.

The local slow link states live beside relay points; the broadcast error,
reference rate, adaptation gate and update coefficient are handwritten scaffolds.
"""
import json,sys
from pathlib import Path
import numpy as np
import torch
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'library'))
import fieldpart as FP
from proprio_online_probe import TRAIN, EXAM

torch.set_num_threads(1)


class PlasticRelay:
 def __init__(self,seed,density,placement):
  self.strip=FP.CloudStrip([None,FP.load(f'frelay_L1H3_s{seed}'),None],density,np.random.default_rng(placement))
  self.h=self.strip.zeros(1)
  self.selected=(self.strip.sl==1)
  self.rd=self.strip.rd[self.selected,0]
  self.s=torch.zeros(len(self.rd))
 @torch.no_grad()
 def step(self,x,scale,learn):
  f=torch.zeros(1,2,2); f[0,0,0]=x
  self.h,a=self.strip.step(self.h,f)
  contribution=self.h[0,self.selected]*self.rd*scale
  raw=float(contribution.sum())
  predicted=float((contribution*(1+torch.tanh(self.s))).sum())
  if learn:
   error=x-predicted
   self.s=torch.clamp(self.s+len(self.rd)*error*contribution,-1.4,1.4)
  return raw,predicted


def run(seed,density,placement,changed=True):
 relay=PlasticRelay(seed,density,placement); records=[]
 def block(x,scale,learn,label):
  for t in range(20):
   raw,out=relay.step(x,scale,learn and t>=15 and abs(x)>=.05)
   if t==19: records.append(dict(phase=label,input=x,raw=raw,corrected=out,
                                   link_min=float(relay.s.min()),link_max=float(relay.s.max())))
 def train(scale,label):
  for _ in range(4):
   for x in TRAIN: block(x,scale,True,label)
 def exam(scale,label):
  for x in EXAM: block(x,scale,False,label)
 train(1.,'learn'); exam(1.,'freeze')
 if changed:
  exam(.75,'change_before'); train(.75,'relearn'); exam(.75,'change_after')
 else:
  train(1.,'intact_learn'); exam(1.,'intact_after')
 return dict(seed=seed,density=density,placement=placement,changed=changed,records=records)


def main():
 rows=[]
 for seed in (1,2,3):
  for density in (.5,1.,2.,3.):
   for placement in (11,29,47):
    rows.append(run(seed,density,placement,True)); rows.append(run(seed,density,placement,False))
    print(seed,density,placement,flush=True)
 def err(r,phase,key='corrected'):
  return max(abs(v[key]-v['input']) for v in r['records'] if v['phase']==phase)
 for density in (.5,1.,2.,3.):
  q=[r for r in rows if r['density']==density and r['changed']]
  intact=[r for r in rows if r['density']==density and not r['changed']]
  print('density',density,'initial pass',sum(err(r,'freeze')<.1 for r in q),'/9',
        'change improves',sum(err(r,'change_after')<err(r,'change_before') for r in q),'/9',
        'max initial',max(err(r,'freeze') for r in q),
        'intact max increase',max(err(r,'intact_after')-err(r,'freeze') for r in intact),flush=True)
 out=Path(__file__).parent/'results/proprio_plastic_20261211.json'
 with out.open('x',encoding='utf-8') as f: json.dump(dict(rows=rows),f,indent=2)

if __name__=='__main__': main()
