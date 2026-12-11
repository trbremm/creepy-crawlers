"""Can relay output links self-normalize with only their two local endpoints?

The individually sensed receiver per link is an abstract contact scaffold, not
implemented by the existing pooled field port. No external error or teacher.
"""
import json,sys
from pathlib import Path
import numpy as np
import torch
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'library'))
import fieldpart as FP
from proprio_online_probe import TRAIN, EXAM

torch.set_num_threads(1)


class LinkRelay:
 def __init__(self,seed,density,placement):
  self.strip=FP.CloudStrip([None,FP.load(f'frelay_L1H3_s{seed}'),None],density,np.random.default_rng(placement))
  self.h=self.strip.zeros(1); self.sel=self.strip.sl==1; self.rd=self.strip.rd[self.sel,0]
  self.s=torch.zeros(len(self.rd))
 @torch.no_grad()
 def step(self,x,contact_scale,hidden_scale,learn):
  fields=torch.zeros(1,2,2); fields[0,0,0]=x
  self.h,_=self.strip.step(self.h,fields)
  pre=self.h[0,self.sel]*torch.sign(self.rd)
  post=pre*contact_scale*(1+torch.tanh(self.s))
  output=float((post*torch.abs(self.rd)).sum()*hidden_scale)
  if learn: self.s=torch.clamp(self.s+1.0*pre*(pre-post),-1.4,1.4)
  return output


def run(seed,density,placement):
 # Four separate copies with matched geometry and independent identical starts.
 keys=('baseline','frozen','local','unseen')
 arms={k:LinkRelay(seed,density,placement) for k in keys}; records=[]
 def block(x,phase,changed,learn):
  for tick in range(20):
   val={}
   for k,a in arms.items():
    contact=.75 if changed and k in ('frozen','local') else 1.
    hidden=.75 if changed and k=='unseen' else 1.
    val[k]=a.step(x,contact,hidden,learn and k in ('local','unseen'))
   if tick==19: records.append(dict(phase=phase,input=x,outputs=val))
 def train(changed,label):
  for _ in range(4):
   for x in TRAIN: block(x,label,changed,True)
 def exam(changed,label):
  for x in EXAM: block(x,label,changed,False)
 train(False,'intact_train'); exam(False,'intact_exam')
 exam(True,'loss_before'); train(True,'loss_train'); exam(True,'loss_after')
 # Exact state equality proves locally invisible attenuation supplied no evidence.
 maxdiff=float(torch.max(torch.abs(arms['local'].s-arms['unseen'].s)))
 unseen_state=float(torch.max(torch.abs(arms['unseen'].s)))
 return dict(seed=seed,density=density,placement=placement,records=records,
             hidden_link_state_max=unseen_state,observed_vs_hidden_state_maxdiff=maxdiff)


def err(row,phase,arm):
 return max(abs(v['outputs'][arm]-v['outputs']['baseline']) for v in row['records'] if v['phase']==phase)


def main():
 rows=[]
 for seed in (1,2,3):
  for density in (.5,1.,2.,3.):
   for placement in (11,29,47):
    r=run(seed,density,placement); rows.append(r); print(seed,density,placement,flush=True)
 for density in (.5,1.,2.,3.):
  q=[r for r in rows if r['density']==density]
  print('density',density,'improve',sum(err(r,'loss_after','local')<err(r,'loss_after','frozen') for r in q),'/9',
        'mean frozen/local/hidden',*[round(float(np.mean([err(r,'loss_after',k) for r in q])),5) for k in ('frozen','local','unseen')],
        'max intact drift',max(err(r,'intact_exam','local') for r in q),
        'max hidden trace',max(r['hidden_link_state_max'] for r in q),flush=True)
 out=Path(__file__).parent/'results/local_link_20261211.json'
 with out.open('x',encoding='utf-8') as f: json.dump(dict(rows=rows),f,indent=2)

if __name__=='__main__': main()
