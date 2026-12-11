"""Compare hand event encoders into the frozen bounded two-way counter."""
import json,sys
from pathlib import Path
import numpy as np
import torch
sys.path[:0]=[str(Path(__file__).resolve().parent.parent/'decide'),str(Path(__file__).resolve().parent.parent/'library')]
import integrator

torch.set_num_threads(1)
N,STEP,T=16,.05,110


def signals():
 p=np.zeros((6,T)); p[0,5:25]=.018; p[1,5:45]=np.tile([.018,-.018],20)
 p[2,5:25]=.018; p[2,50:70]=-.018
 p[3,5:30]=.03; p[3,45:70]=-.03
 p[4,5:13]=.12
 p[5,5:17]=.01; p[5,47:59]=-.01
 return p


@torch.no_grad()
def run(seed,kind):
 values=signals(); B=len(values); counter=integrator.Counter(B,m=1.,seed=17,part=f'twoway_s{seed}',ns=N,start=.5)
 theta=np.zeros(B); integer=np.full(B,8); pending=np.zeros(B); trace=[]
 for t in range(T):
  delta=values[:,t]; theta=np.clip(theta+delta,-.4,.4)
  if kind=='remainder':
   pending+=delta/STEP
   event=np.where(pending>=.5,1,np.where(pending<=-.5,-1,0))
  else: event=np.clip(np.sign(delta)*np.floor(np.abs(delta/STEP)+.5),-1,1).astype(int)
  event=np.where((integer==N)&(event>0),0,event); event=np.where((integer==0)&(event<0),0,event)
  integer=np.clip(integer+event,0,N)
  if kind=='remainder':
   pending-=event
   pending=np.where((integer==N)&(pending>0),0,pending)
   pending=np.where((integer==0)&(pending<0),0,pending)
  counter.tick(event>0,event!=0)
  trace.append(dict(tick=t,input=delta.tolist(),truth=theta.tolist(),event=event.tolist(),
                    exact_count=((integer-8)*STEP).tolist(),volume=(counter.level()*.8-.4).tolist(),pending=pending.tolist()))
 patterns=[]
 for j,name in enumerate(('slow','alternating','reversal','saturation','fast_burst','pause_reverse')):
  a=np.array([r['truth'][j] for r in trace]); b=np.array([r['exact_count'][j] for r in trace]); c=np.array([r['volume'][j] for r in trace])
  patterns.append(dict(name=name,encoder_rmse=float(np.sqrt(np.mean((b-a)**2))),volume_rmse=float(np.sqrt(np.mean((c-a)**2))),
                       encoder_max=float(np.max(np.abs(b-a))),volume_max=float(np.max(np.abs(c-a))),end_error=float(c[-1]-a[-1])))
 return dict(seed=seed,kind=kind,patterns=patterns,trace=trace)


def main():
 rows=[run(s,k) for s in (1,2,3) for k in ('round','remainder')]
 for r in rows:
  print('seed',r['seed'],r['kind'],[(p['name'],round(p['encoder_rmse'],3),round(p['volume_rmse'],3),round(p['volume_max'],3)) for p in r['patterns']],flush=True)
 out=Path(__file__).parent/'results/gyro_encoder_20261211.json'
 with out.open('x',encoding='utf-8') as f: json.dump(dict(step_rad=STEP,rows=rows),f,indent=2)

if __name__=='__main__': main()
