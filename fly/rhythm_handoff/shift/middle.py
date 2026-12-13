"""Matched middle fields and a Pascal fan. Train only from future light."""
from train import *
import math

def layout(shape):
    idx=t.arange(12)
    if shape in ('pascal','equal'):
        # Branch positions are in half-column units. Merge coincident paths.
        paths={0:1}
        for _ in range(2):
            nxt={}
            for i,n in paths.items():
                for j in (i-1,i+1):
                    nxt[j]=nxt.get(j,0)+n
            paths=nxt
        assert paths=={-2:1,0:2,2:1}
        eye=t.eye(12)
        a=t.cat([eye.roll(i//2,1) for i in paths])
        b=eye.repeat(3,1)
        count=t.tensor(list(paths.values()) if shape=='pascal' else [1]*3).repeat_interleave(12)
        return a,b,count/count.sum()
    theta=(t.arange(36)-1)*math.pi/18
    z=((t.arange(36)%3)-1)*2/3 if shape=='sphere' else t.zeros(36)
    # Z distance to each input ring is constant within each normalized row.
    dots=t.cos(theta[:,None]-idx*math.pi/6)*t.sqrt(1-z[:,None]**2)
    kernel=t.softmax((dots-1)/.29**2,1)
    return kernel,kernel,t.ones(36)/36

def features(a,b,params,layout):
    w,bias,_=params
    def enc(x):
        p=patches(x)
        return t.tanh(t.stack([p,p.flip(2)])@w+bias)
    old,now=enc(a),enc(b)
    l,r,m=layout
    def path(x,y):
        q=x[0]*y[1]-x[1]*y[0]
        mean=(x[0]+x[1]+y[0]+y[1])/4-t.tanh(bias)
        power=sum((v-t.tanh(bias)).square() for v in [x[0],x[1],y[0],y[1]])/4
        return t.cat([(q*f*m[:,None]).sum(1) for f in (1,mean,power)],1)
    if t.equal(l,r):
        return path(l@old,r@now)
    return (path(l@old,r@now)+path(r@old,l@now))/2

def dataset(seed,n,params,layout):
    t.manual_seed(seed)
    a,b,c,_=sample(n)
    x=t.cat([features(aa,bb,params,layout) for aa,bb in zip(a.split(256),b.split(256))])
    return x.double(),slope(b).double(),(c-b).double()

for seed in (1,2,3):
    model=json.loads(Path(f's{seed}.json').read_text())
    params=[t.tensor(model[k]) for k in ('w','bias','g')]
    results={}
    for shape in ('ring','sphere','equal','pascal'):
        kernels=layout(shape)
        x,s,d=dataset(9610+seed,16000,params,kernels)
        xx,ss,dd=dataset(100431,4096,params,kernels)
        out=dict(kernels=[v.tolist() for v in kernels],tests=[])
        for order in (2,3,4):
            size=8*(order-1)
            z=x[:,:size]
            gram=z.T@(z*s.square().sum(1,keepdim=True))
            rhs=z.T@(s*d).sum(1)
            coeff=t.linalg.solve(gram+t.eye(size)*1e-5,rhs)
            u=xx[:,:size]@coeff
            loss=float((u[:,None]*ss-dd).square().sum()/dd.square().sum())
            a,b,_=model['sample']
            example=float(features(t.tensor([a])-.05,t.tensor([b])-.05,params,kernels)[0,:size].double()@coeff)
            out['tests'].append(dict(order=order,weights=coeff.tolist(),ratio=loss,example=example))
        print(seed,shape,[round(v['ratio'],4) for v in out['tests']],flush=True)
        results[shape]=out
    Path(f'middle{seed}.json').write_text(json.dumps(results))
