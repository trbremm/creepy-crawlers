"""Exact controls and a separate binary receiver. No trained weights."""
import json
from pathlib import Path
import numpy as np
from sieve_decoder import N, BANK, WIDTH, predict, choose, comb, decode

def encode(x,mode):
    bits=f'{mode:08b}'
    records=[]
    for i in range(0,len(x),N):
        arm=choose(x,i,mode)
        indices=[j for j in range(N) if x[i+j]^predict(x,i+j,arm)]
        k=len(indices)
        w=WIDTH[k]
        rank=sum(comb(j,h+1) for h,j in enumerate(indices))
        block='0'+f'{k:08b}'+(f'{rank:0{w}b}' if w else '')
        if len(block)>N+1:
            block='1'+''.join(map(str,x[i:i+N]))
        bits+=block
        records.append([arm,k,len(block)])
    assert decode(bits)==x
    return dict(bits=len(bits),blocks=records)

def delay(x,d):
    return np.pad(x[:-d],(d,0))

def geometry():
    t=np.arange(8*13*6)
    a,b=[np.cos(2*np.pi*t/p) for p in (8,13)]
    x=a+b
    def diff(x,d):
        return x-delay(x,d)
    e=diff(x,8)
    rms=lambda y:float(np.mean(y[32:]**2)**.5)
    result=dict(mixture=list(map(rms,[x,e,diff(x,13),diff(e,13),diff(e,12)])))
    for g in (.5,1.,1.1):
        for s in (-1,1):
            y=np.zeros(8)
            y[0]=1
            for i in range(1,len(y)):
                y[i]=s*g*y[i-1]
            result[f'feedback{s*g}']=y.tolist()
            result[f'tap{s*g}']=[1,s*g]+[0]*6
    # Hold the attenuated straight path's wave RMS equal to the mistimed tap.
    gain=rms(diff(a,9))/rms(a)
    missing=a.copy()
    missing[96]=0
    result['matched_gain']=[gain,rms(diff(a,9)),rms(gain*a),
        max(abs(diff(missing-a,9))),max(abs(gain*(missing-a)))]
    return result

def rain(r):
    # Covered windows, independent initial sample per window, 32 comparisons.
    draw=lambda p,n=512: (r.random((n,33))<p).astype(int)
    count=lambda a:np.count_nonzero(np.diff(a),axis=1)
    train=count(draw(.5,2048))
    hist=np.bincount(train,minlength=33)
    cdf=(1+np.cumsum(hist))/(1+len(train))
    results=dict(hist=hist.tolist())
    for name,p in [('same',.5),('shift',.1),('dry',0),('high',1)]:
        x=draw(p)
        k=count(x)
        alarm=cdf[k]<.01
        results[name]=[float(k.mean()),int(alarm.sum()),int((alarm & (x.sum(1)==0)).sum())]
    # Online sliding low-error alarm after a change, also count spurious crossings.
    for name,p in [('continue',.5),('stop',0),('bias',.1)]:
        x=np.hstack((draw(.5),draw(p)))
        k=np.cumsum(abs(np.diff(x)),axis=1)
        w=k[:,32:]-k[:,:-32]
        alarms=cdf[w]<.01
        results[name+'_first']=np.where(alarms.any(1),alarms.argmax(1)+1,34).tolist()
    return results

def run(seed):
    r=np.random.default_rng(seed)
    n=8192
    t=np.arange(n)
    a,b,c=[r.integers(0,2,d)[t%d] for d in (8,13,9)]
    noise=r.integers(0,2,n)
    gap=a.copy()
    gap[::257]^=1
    other=r.integers(0,2,n)
    # A and B have fair marginals. Their relation repeats every eight ticks.
    partner=noise^a
    data=dict(period=a,offset=c,mix=a^b,outliers=gap,noise=noise,
              switch=np.where(t<n//2,a,b),partner=partner,
              relation=noise^partner,wrong=noise^other,arrival=np.where(t<n//2,noise,a))
    codes={name:{m:encode(x.tolist(),m) for m in (0,2,3,4,5,255)} for name,x in data.items()}
    for name,row in codes.items():
        print(seed,name,*[v['bits'] for v in row.values()],row[255]['blocks'][31:34])
    return dict(codes=codes,rain=rain(r),motifs=[x[:d].tolist() for x,d in zip((a,b,c),(8,13,9))])

if __name__=='__main__':
    root=Path(__file__).parent
    result=dict(geometry=geometry(),decoder_bits=8*(root/'sieve_decoder.py').stat().st_size,
                runs=[run(i) for i in (143,271,509)])
    for i in range(1000):
        path=root/'results'/('sieve_code'+(str(i) if i else '')+'.json')
        if not path.exists():
            with path.open('x') as f:
                json.dump(result,f)
            break
