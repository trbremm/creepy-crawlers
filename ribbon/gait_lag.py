import os,sys,math,numpy as np,torch
os.environ['TAG']='_l1n24'; os.environ['LAG']='1'
sys.path.insert(0,'ribbon'); import gait as G
P0=G.load('gait_body_ref_l1n24',0)
pool={(j,s):G.load(f'gait_{j}_sandwich_s{s}_l1n24',s) for j in ('body','invert') for s in (1,2,3)}; names=list(pool)
g=np.random.default_rng(5)
# lag in ticks per slice: phase(deg)/360*P ; per board, per period band
for b in range(6):
    pick=[names[j] for j in g.integers(0,6,16)]
    Ps=[P0]+[pool[k] for k in pick]; segs=[(i+1,6,k[0]) for i,k in enumerate(pick)]
    owner,jobs,di=G.layout(segs,True); T=len(owner)+G.WARM+G.TAIL
    for Pfix in (12,18,24):
        rng=np.random.default_rng(b); P,ph,clock=G.make_clock(32,T,rng)
        P=torch.full_like(P,float(Pfix)); clock=torch.sin(2*math.pi*torch.arange(T)[None]/P+ph)
        Y,start=G.design(P,ph,jobs,T); out=G.run_t(Ps,owner,clock,T)
        a,bq,_=G._fit(out,P,ph,jobs,start,T); phi=torch.atan2(bq,a).median(0).values.numpy()
        ticks=-np.unwrap(phi)/(2*math.pi)*Pfix   # extra delay in ticks (positive = late)
        # per piece: extra delay inside parts vs across ports
        starts=[i for i in range(len(jobs)) if jobs[i]!='port' and (i==0 or jobs[i-1]=='port')]
        inpart=[ticks[s+5]-ticks[s] for s in starts]; across=[ticks[starts[i+1]]-ticks[starts[i]+5] for i in range(len(starts)-1)]
        print(f'board {b} P{Pfix}: tail late {ticks[-1]:+.2f} ticks; per part {np.mean(inpart):+.3f}±{np.std(inpart):.3f}; per port {np.mean(across):+.3f}±{np.std(across):.3f}')
