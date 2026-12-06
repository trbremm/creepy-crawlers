import sys, json, numpy as np; sys.path.insert(0,'.'); import tentskill as ts
from concurrent.futures import ProcessPoolExecutor
def grid(a):
    kp,kd=a; return (np.mean([ts.episode('reach', ts.HandCtl(kp,kd,8), 330_000+j)['score'] for j in range(12)]),kp,kd)
def run(k):
    if isinstance(k,tuple): kp,kd=k; f=lambda n_: ts.HandCtl(kp,kd,n_); k='hand'
    else: th=np.load(f'tskill_reach_{k}.npz')['theta']; f=lambda n_: ts.CellCtl(th,n_)
    return k, {n: ts.tests('reach', f, n=n) for n in (8,16)}
if __name__=='__main__':
    with ProcessPoolExecutor(8) as ex:
        G=max(ex.map(grid,[(p,d) for p in (5,10,20,40) for d in (1,3,10)])); print('hand best',G)
        R=dict(ex.map(run,['1','2','3',(G[1],G[2])]))
    for k,v in R.items(): print(k, {n:{a:round(b,2) for a,b in v[n].items() if a in('end_dist_cm','within_10cm','time_to_10cm')} for n in v})
    R['hand_gains']=G[1:]; json.dump(R,open('scores.json','w'))
