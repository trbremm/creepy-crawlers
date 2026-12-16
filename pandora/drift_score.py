"""Offline evaluation only. Never provides a direction to T1."""
from .drift import Path,ROOT,prepare,rows,worker,read_state,math,save,encode
import numpy as np
import sys


def evaluate(p,path,live=False):
    b=prepare(p)
    head,*frames=rows(path)
    samples=[r['sample'] for r in frames]
    with worker('drift') as run:
        result=run(b,None,samples)
        control=run(b,None,samples,noRead=True)
    rr=result['rows']
    if live:
        assert rr==[r['intent'] for r in frames]
        assert result['state']==read_state(path.with_suffix('.json'),b)['state']
    valid=[i for i in range(4,len(samples)) if all(
        'applied_roll' in a['ports'] and 'velocity' in a['ports'] and 'collision' not in a['ports']
        for a in samples[i-4:i+1])]
    if len(valid)<30:raise ValueError('not enough usable samples')
    x=np.array([[n/b['body']['drive'] for j in range(5) for n in samples[i-j]['ports']['applied_roll']] for i in valid])
    y=np.array([samples[i]['velocity'] for i in valid])
    def fit(X,Y):
        return np.linalg.solve(X.T@X+.25*np.eye(X.shape[1]),X.T@Y)
    mid=len(x)//2
    full=np.column_stack([np.ones(len(x)),x])
    a=fit(full[:mid],y[:mid])
    c=fit(full[mid:],y[mid:])
    def rmse(X):
        err=X[mid:]@fit(X[:mid],y[:mid])-y[mid:]
        return float(np.sqrt(np.mean(np.sum(err**2,axis=1))))
    calculate=lambda v:round(math.degrees(-math.atan2(v[1],v[0]))%360,1)
    estimate=rr[-1]['terrain']['drift']
    # Under the identical sensor stream, compare field readout with the extra port cut.
    score=dict(samples=len(samples),usable=len(valid),first=a[0].tolist(),second=c[0].tolist(),
               estimated=estimate,candidate_bearing=calculate(estimate),
               disagreement_deg=abs((calculate(a[0])-calculate(c[0])+180)%360-180),
               rmse_bias=rmse(full),rmse_no_bias=rmse(x),
               changed=sum(encode(i,0)[:2]!=encode(j,0)[:2] for i,j in zip(rr,control['rows'])),
               sectors=sorted(set(f['angle']//45 for f in frames if f['motor'])),
               collisions=sum('collision' in s['ports'] for s in samples),
               travel_m=frames[-1]['travel_m'],reproduced_live=live)
    print(path.parent.name,score,flush=True)
    return score


if __name__=='__main__':
    p=Path(sys.argv[1])
    for key in sys.argv[2:]:
        live=key.startswith('run-')
        source=p/key if live else ROOT/'frankenbolt-console'/key/'session-000001'
        save(p/(key+'.json'),evaluate(p,source/'window-01.jsonl',live))
