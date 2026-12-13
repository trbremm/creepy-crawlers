"""Run the frozen clocks through the original Pascal tree, tracker and counters."""
from school import *

MODELS=[json.loads(Path(f'clock{i}.json').read_text()) for i in [1,2,3]]

def frame_inputs(w):
    return np.repeat(w,T,axis=0)

def schedules(raw):
    sync=np.zeros_like(raw,bool)
    sync[::T]=True
    fixed=sync.copy()
    fixed[:,1]=np.roll(sync[:,1],4)
    fixed[0]=True
    early=fixed.copy()
    early[40*T:]=sync[40*T:]
    yield 'sync',0,sync
    yield 'four',0,fixed
    yield 'early',0,early
    signals=features(raw)
    for m in MODELS:
        n=m['seed']
        theta=np.array(m['theta'])
        ev=ticks(theta,signals)
        yield 'learned',n,ev
        for i in [0,1]:
            yield 'shared'+str(i),n,np.repeat(ev[:,i:i+1],2,axis=-1)
        yield 'swap',n,ticks(theta[::-1],signals)
        yield 'initial',n,ticks(np.array(m['initial']),signals)
        yield 'constant',n,ticks(theta,(0*signals[0],0*signals[1]))
        # Move the same event patterns to an unrelated phase within the input.
        rolled=np.roll(ev,3,axis=0)
        rolled[0]=True
        yield 'roll',n,rolled

def measurements(pred,w):
    x=pred[40:]
    y=w[40:]
    hit=(x[:,0]-x[:,1])*np.sign(y[:,0]-y[:,1])
    keep=y[:,0]!=y[:,1]
    return [float(np.mean((pred-w)**2)),float(np.mean((pred[:40]-w[:40])**2)),
            float(np.mean((x-y)**2)),float(np.mean((x-y[:,::-1])**2)),
            float(np.mean(((hit>0)+.5*(hit==0))[keep]))]

def evaluate(data,filename):
    rows=[]
    patterns=[]
    for case,idx,w,p,raw,arms in data:
        for method,n,ev in arms:
            drive=circuit(raw,ev,p)
            assert abs(drive).max()<4
            strings=pulses(drive)
            patterns.append(((strings.astype(np.int16)+1)@(3**np.arange(T))).astype(np.int16))
            transmitted=hold(raw,ev)
            lag=np.arange(len(ev))[:,None]-np.maximum.accumulate(ev*np.arange(len(ev))[:,None],axis=0)
            rows.append(dict(case=case,index=idx,arm=method,seed=n,
                analog=measurements(drive.mean(-1),w),
                interval=(len(ev)/ev.sum(0)).tolist(),
                age=lag.mean(0).tolist(),different=float((ev[:,0]!=ev[:,1]).mean()),
                changes=(np.diff(transmitted,axis=0)!=0).sum(0).tolist(),
                stale=float((transmitted!=raw).mean())))
    keys=np.stack(patterns)
    unique,inverse=np.unique(keys,return_inverse=True)
    inverse=inverse.reshape(keys.shape)
    strings=((unique[:,None]//3**np.arange(T))%3-1).astype(np.int8)
    print('Distinct pulse sequences',len(strings),flush=True)
    targets={(case,i):w for case,i,w,*_ in data}
    for k in range(1,4):
        counts=np.concatenate([counter_values(chunk,1,k)
            for chunk in np.array_split(strings,(len(strings)+511)//512)])
        for r,key in zip(rows,inverse):
            pred=counts[key].mean(-1)*4/T
            r[f's{k}']=measurements(pred,targets[r['case'],r['index']])
    Path(filename).write_text(json.dumps(rows,separators=(',',':')))
    return rows

def summary(rows):
    for case in dict.fromkeys(r['case'] for r in rows):
        print(case,'arm, seed, whole/prefix/suffix RMS, choice, swaps (majority), intervals')
        for method,n in dict.fromkeys((r['arm'],r['seed']) for r in rows if r['case']==case):
            block=[r for r in rows if (r['case'],r['arm'],r['seed'])==(case,method,n)]
            scores=np.array([[r[f's{k}'] for k in (1,2,3)] for r in block])
            avg=scores.mean((0,1))
            swaps=((scores[:,:,2]>scores[:,:,3]).sum(1)>=2).sum()
            print(method,n,*np.round(np.sqrt(avg[:3]),3).tolist(),round(avg[4],3),int(swaps),
                  np.mean([r['interval'] for r in block],0).round(2).tolist())

def bench():
    data=[]
    for k,kind in enumerate(('random','smooth','independent')):
        for i in range(12):
            w,p=source(81201+12*k+i,kind,i)
            raw=frame_inputs(w)
            data.append((kind,i,w,p,raw,list(schedules(raw))))
    return data

if __name__=='__main__':
    summary(evaluate(bench(),'results.json'))
