"""Teacher-forced field-volume residual pilot, not a closed-loop event encoder."""
import json,sys
from pathlib import Path
import numpy as np
import torch
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'library'))
import fieldpart as FP

torch.set_num_threads(1)
T,STEPS=30,200
SEEDS=(11,29,47); DENS=(.5,1.,2.,3.)


def data(rng,b):
 delta=np.zeros((b,T),np.float32)
 for i in range(b):
  for start in range(0,T,5):
   delta[i,start:start+5]=rng.choice([0.,-1.,1.])*rng.uniform(.08,.4)
 target=np.zeros((b,T),np.float32); ev=np.zeros((b,T),np.float32); r=np.zeros(b,np.float32)
 for t in range(T):
  r+=delta[:,t]
  ev[:,t]=np.where(r>=.5,1.,np.where(r<=-.5,-1.,0.))
  r-=ev[:,t]; target[:,t]=r
 x=np.stack((delta,ev*.4),-1)
 return torch.tensor(x),torch.tensor(target)


class Model(torch.nn.Module):
 def __init__(self,seed): super().__init__(); self.p=FP.FieldPart(seed)
 def forward(self,x,m,seed):
  st=FP.CloudStrip([None,None,self.p,None],m,np.random.default_rng(seed)); h=st.zeros(len(x)); outputs=[]
  for t in range(x.shape[1]):
   f=torch.zeros(len(x),3,2); f[:,:2,0]=x[:,t]
   h,a=st.step(h,f); outputs.append(a[:,2,0])
  return torch.stack(outputs,1)


def main():
 results=[]
 for seed in SEEDS:
  torch.manual_seed(seed); rng=np.random.default_rng(seed); model=Model(seed); opt=torch.optim.Adam(model.parameters(),lr=.01)
  for i in range(STEPS):
   x,y=data(rng,24); m=1. if i<50 else float(rng.choice(DENS)); out=model(x,m,int(rng.integers(2**30)))
   loss=((out[:,1:]-y[:,:-1])**2).mean(); opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(model.parameters(),1); opt.step()
   if i in (0,99,199): print('seed',seed,'step',i+1,'loss',round(float(loss),4),flush=True)
  x,y=data(np.random.default_rng(9000+seed),128); scores=[]
  with torch.no_grad():
   for m in DENS:
    out=model(x,m,70000+seed); diff=out[:,1:]-y[:,:-1]
    scores.append(dict(density=m,rmse=float(torch.sqrt((diff**2).mean())),zero_rmse=float(torch.sqrt((y[:,:-1]**2).mean()))))
  print('seed',seed,[(s['density'],round(s['rmse'],3),round(s['zero_rmse'],3)) for s in scores],flush=True)
  results.append(dict(seed=seed,scores=scores,weights={k:v.detach().numpy().tolist() for k,v in model.state_dict().items()}))
 out=Path(__file__).parent/'results/residual_school_20261211.json'
 with out.open('x',encoding='utf-8') as f: json.dump(dict(steps=STEPS,results=results),f,indent=2)

if __name__=='__main__': main()
