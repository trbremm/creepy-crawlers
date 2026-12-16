"""One six-way reader, shared across time scales. No pair identity supplied."""
from .waves import np, dna, save, Path


def run(folder):
    b=dna.grow(dna.write())
    n=len(b['bonds'])
    B=np.zeros((48,n))
    axis=np.zeros(n)
    g=np.array(b['geometry']['xyz'])
    for k,(i,j,l) in enumerate(b['bonds']):
        B[[i,j],k]=1
        axis[k]=(g[j,0]-g[i,0])/l
    B=B[B.any(axis=1)]
    L=np.eye(n)-.5*B.T@(B/B.sum(1,keepdims=True))
    eig,V=np.linalg.eigh(L)
    K=.08*np.eye(n)+.85*L
    ks=.08+.85*eig
    rng=np.random.default_rng(10831)
    bank=ks[rng.permutation(n)]
    widths=np.array([5,6,9,10,14,15])
    labels=np.array([np.concatenate([rng.permutation(6) for _ in range(24)]) for i in range(16)])
    lights=[];ends=[]
    for row in labels:
        signal=[];indices=[]
        for t,label in enumerate(row):
            base=20 if t<72 else rng.uniform(24,30)
            gap=rng.integers(13,21)
            for x in range(-gap-widths[label],1):
                level=base*3 if -widths[label]<=x<0 else base
                signal.append(level+(rng.random()-.5)*(1 if t<72 else 3))
            indices.append(len(signal)-1)
        lights.append(signal);ends.append(indices)
    ends=np.array(ends)
    T=max(map(len,lights))
    light=np.array([s+[s[-1]]*(T-len(s)) for s in lights]).T
    # Match damping and impulse response at the first step. Bank has the same
    # eigenfrequencies as the coupled graph, with all exchange removed.
    springs={'coupled':K,'same_frequency':np.mean(ks),'bank':bank}
    for i,k in enumerate(np.linspace(ks.min(),ks.max(),13)):
        springs['common_'+str(i)]=k
    x={name:np.zeros((16,n)) for name in (*springs,'native','tuning')}
    v={name:np.zeros_like(x[name]) for name in (*springs,'tuning')}
    data={name:np.empty((16,144,n)) for name in x}
    mix=np.eye(n)-(1-np.exp(-.3))*L
    for t,level in enumerate(light):
        prev=light[max(0,t-1)]
        force=.12*np.clip(np.tanh(4*(level-prev)/prev)[:,None]*axis-.12,0,1)
        for key,k in springs.items():
            restoring=x[key]@k if key=='coupled' else x[key]*k
            v[key]=.80*v[key]-restoring+force
            x[key]+=v[key]
        x['native']=np.exp(-.1/.42)*(x['native']@mix)+force
        # Same mixed polarity signal at every candidate frequency. Pick one
        # scalar using only the first half, with last 36 training trials as validation.
        v['tuning']=.80*v['tuning']-ks*x['tuning']+force.mean(1,keepdims=True)
        x['tuning']+=v['tuning']
        i,j=np.where(ends==t)
        for key in x:data[key][i,j]=x[key][i]
    data['smooth']=data['coupled']@V[:,:8]
    data['middle']=data['coupled']@V[:,8:40]
    data['fine']=data['coupled']@V[:,40:]
    data['scrambled_basis']=data['coupled']@V
    def centres(f,l,end):
        return np.stack([f[:end][l[:end]==i].mean(0) for i in range(6)])
    selected=[]
    for i,l in enumerate(labels):
        def validation(name):
            f=data[name][i]
            pred=((f[36:72,None,:]-centres(f,l,36))**2).sum(2).argmin(1)
            return int((pred==l[36:72]).sum())
        selected.append(max([k for k in springs if k.startswith('common_')]+['same_frequency'],key=validation))
    data['selected_common']=np.stack([data[name][i] for i,name in enumerate(selected)])
    result={}
    for name,tensor in data.items():
        counts=[];per_width=np.zeros(6,dtype=int)
        for f,l in zip(tensor,labels):
            if name=='tuning':
                valid=np.abs(f[36:72,None,:]-centres(f,l,36)).argmin(1)
                best=(valid==l[36:72,None]).sum(0).argmax()
                f=f[:,best:best+1]
            pred=((f[72:,None,:]-centres(f,l,72))**2).sum(2).argmin(1)
            correct=pred==l[72:]
            counts.append(int(correct.sum()))
            per_width+=np.bincount(l[72:][correct],minlength=6)
        result[name]=dict(total=sum(counts),counts=counts,per_width=per_width.tolist())
    assert result['coupled']==result['scrambled_basis']
    print({k:v['total'] for k,v in result.items()})
    save(folder/'bank.json',dict(widths=widths.tolist(),samples=1152,scores=result,selected=selected))


if __name__=='__main__':
    import sys
    run(Path(sys.argv[1]))
