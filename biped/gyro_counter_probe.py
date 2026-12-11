"""Frozen two-way relay counter as a bounded quantized angular integrator."""
import json, sys
from pathlib import Path
import numpy as np
import torch
sys.path[:0] = [str(Path(__file__).resolve().parent.parent/'decide'), str(Path(__file__).resolve().parent.parent/'library')]
import integrator

torch.set_num_threads(1)
N, STEP, T = 16, .05, 140


def schedules():
    p = np.zeros((6,T),dtype=np.int8)
    p[0,5:13]=1; p[0,73:81]=-1
    p[1,5:85]=np.tile([1,-1],40)
    p[2,5:29]=1; p[2,45:61]=-1
    p[3,5:55]=np.tile([1,1,1,-1,-1],10); p[3,70:90]=np.tile([-1,-1,-1,1,1],4)
    p[4,5:12]=1; p[5,5:12]=-1
    return p


@torch.no_grad()
def trial(part, density, placement):
    events=schedules(); b=len(events)
    c=integrator.Counter(b,m=density,seed=placement,part=part,ns=N,start=.5)
    count=np.full(b,N//2); raw=[]; truth=[]
    for t in range(T):
        e=events[:,t]; c.tick(e>0,e!=0)
        count=np.clip(count+e,0,N)
        raw.append((c.level()*.8-.4).tolist()); truth.append(((count-N/2)*STEP).tolist())
    raw=np.array(raw).T; truth=np.array(truth).T
    rows=[]
    for i,name in enumerate(('pulse_hold_reverse','alternating','saturate_reverse','mixed','positive_hold','negative_hold')):
        err=raw[i]-truth[i]
        rows.append(dict(pattern=name,rmse=float(np.sqrt(np.mean(err**2))),max_error=float(np.max(np.abs(err))),
                         hold_last10_max_error=float(np.max(np.abs(err[-10:]))),
                         angle=raw[i].tolist(),reference=truth[i].tolist(),events=events[i].tolist()))
    return dict(part=part,density=density,placement=placement,patterns=rows)


def main():
    rows=[]
    for part in ('twoway_s1','twoway_s2','twoway_s3'):
        for density in (.5,1.,2.,3.):
            for placement in (11,29,47):
                r=trial(part,density,placement); rows.append(r)
                print(part,density,placement,'worst rmse',round(max(x['rmse'] for x in r['patterns']),3),
                      'worst hold',round(max(x['hold_last10_max_error'] for x in r['patterns']),3),flush=True)
    out=Path(__file__).parent/'results/gyro_counter_20261211.json'
    with out.open('x',encoding='utf-8') as f: json.dump(dict(ns=N,step_rad=STEP,rows=rows),f,indent=2)

if __name__=='__main__': main()
