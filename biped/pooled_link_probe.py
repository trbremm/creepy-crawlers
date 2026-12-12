"""Local plastic links driven by actual pooled receiving-neuron activity.

Six arms share one sampled, distance-wired point cloud. Only the inter-relay
links are plastic or attenuated. The isolated-contact arm is an ideal scaffold.
"""
import json,sys
from pathlib import Path
import numpy as np
import torch
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'library'))
import fieldpart as FP
import port as PT

torch.set_num_threads(1)
ARMS=('intact','loss_frozen','loss_pooled','intact_pooled','loss_isolated','hidden_pooled')
TRAIN=((0.,0.),(.25,0.),(-.25,0.),(.15,0.),(-.15,0.),(0.,.25),(0.,-.25),(0.,.15),(0.,-.15))
EXAM=((.2,0.),(-.2,0.),(0.,.2),(0.,-.2),(.17,.11),(-.17,-.11))


class Board:
 def __init__(self,seed,density,placement):
  p=FP.load(f'frelay_L1H3_s{seed}')
  self.strip=FP.CloudStrip([None,p,p,None],density,np.random.default_rng(placement))
  st=self.strip; self.h=st.zeros(len(ARMS)); self.w=st.W.detach().clone()
  self.mask=((st.sl[:,None]==2)&(st.sl[None,:]==1)&(self.w!=0))
  if not self.mask.any(): raise RuntimeError('No inter-relay links')
  self.s=torch.zeros(len(ARMS),*self.w.shape); self.nlink=int(self.mask.sum())
 @torch.no_grad()
 def step(self,vector,loss,learn):
  st=self.strip; scale=torch.ones(len(ARMS));
  if loss: scale[1]=scale[2]=scale[4]=.75
  w=self.w[None].expand(len(ARMS),-1,-1).clone()
  multiplier=(1+torch.tanh(self.s))*scale[:,None,None]
  w=torch.where(self.mask[None],w*multiplier,w)
  drive=torch.bmm(w,self.h.unsqueeze(-1)).squeeze(-1)
  hn=(1-PT.ALPHA)*self.h+PT.ALPHA*torch.tanh(st.A[None]*self.h+drive+st.base[None])
  f=torch.zeros(len(ARMS),2,2); f[:,0,:]=torch.tensor(vector)
  fset=torch.einsum('bfc,nfc->bn',f,st.fw)
  self.h=torch.where(st.isf[None],fset,hn)
  arrows=st.arrows(self.h)[:,2,:].clone()
  if loss: arrows[5]*=.75
  if learn:
   pre=torch.sign(self.w)[None,:,:]*self.h[:,None,:]
   post=self.h[:,:,None]
   change=.02*pre*(pre-post)*self.mask[None]
   ideal_post=pre[4]*scale[4]*(1+torch.tanh(self.s[4]))
   change[4]=.02*pre[4]*(pre[4]-ideal_post)*self.mask
   change[0]=0; change[1]=0
   self.s=torch.clamp(self.s+change,-1.4,1.4)
  return arrows.cpu().numpy()


def run(seed,density,placement):
 b=Board(seed,density,placement); records=[]
 def block(v,label,loss,learn):
  for _ in range(12): a=b.step(v,loss,learn)
  records.append(dict(phase=label,input=v,outputs={n:a[i].tolist() for i,n in enumerate(ARMS)}))
 def expose(label,loss):
  for _ in range(2):
   for v in TRAIN: block(v,label,loss,True)
 def exam(label,loss):
  for v in EXAM: block(v,label,loss,False)
 expose('intact_exposure',False); exam('intact_exam',False)
 exam('loss_before',True); expose('loss_exposure',True); exam('loss_after',True)
 return dict(seed=seed,density=density,placement=placement,links=b.nlink,
             hidden_vs_intact_state=float(torch.max(torch.abs(b.s[5]-b.s[3]))),records=records)


def errors(row,phase,arm):
 return [float(np.linalg.norm(np.array(v['outputs'][arm])-v['outputs']['intact'])) for v in row['records'] if v['phase']==phase]


def main():
 rows=[]
 for seed in (1,2,3):
  for density in (.5,1.,2.,3.):
   for placement in (11,29,47):
    row=run(seed,density,placement); rows.append(row)
    print(seed,density,placement,'links',row['links'],flush=True)
 for m in (.5,1.,2.,3.):
  q=[r for r in rows if r['density']==m]
  e=lambda arm:float(np.mean([np.mean(errors(r,'loss_after',arm)) for r in q]))
  print('density',m,'frozen/pooled/isolated/hidden',*[round(e(a),5) for a in ('loss_frozen','loss_pooled','loss_isolated','hidden_pooled')],
        'intact max drift',round(max(max(errors(r,'intact_exam','intact_pooled')) for r in q),5),flush=True)
 out=Path(__file__).parent/'results/pooled_link_20261211.json'
 with out.open('x',encoding='utf-8') as f: json.dump(dict(arms=ARMS,train=TRAIN,exam=EXAM,rows=rows),f,indent=2)

if __name__=='__main__': main()
