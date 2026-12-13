"""Seam as point clouds: does retention per crossing depend on point density or terminal spread?"""
import numpy as np, json
W0 = np.sqrt(1/np.arctanh(.75))
def retention(n, rho, rng, width=W0, laps=8):
    # n points per terminal, scattered in a disc of radius rho (uniform) around x=+-1
    pts=[]; side=[]
    for s in (-1,1):
        r=rho*np.sqrt(rng.random(n)); a=2*np.pi*rng.random(n)
        pts.append(np.c_[s+r*np.cos(a), r*np.sin(a)]); side+= [s]*n
    P=np.vstack(pts); side=np.array(side)
    # receivers for the next lap are the same points (a loop); crossing mirrors x, axial gap 1
    R=P.copy(); R[:,0]*=-1
    d2=((R[:,None,:]-P[None,:,:])**2).sum(-1)+1
    M=np.exp(-.5*d2/width**2); M/=M.sum(1,keepdims=True)
    x=np.where(side<0,1.,-1.)  # pure difference
    d0=(x[side<0].mean()-x[side>0].mean())/2
    m0=x.mean()
    for _ in range(laps): x=M@x
    d=(x[side<0].mean()-x[side>0].mean())/2
    # sign per crossing alternates; magnitude
    per=(abs(d/d0))**(1/laps)
    return per, np.sign(d/d0), x.mean()-m0
out={}
rng=np.random.default_rng(20261212)
for rho in (0,.1,.2,.3,.5):
    for n in (4,8,16,24):
        v=[retention(n,rho,rng) for _ in range(30)]
        per=np.array([a for a,_,_ in v]); sg=[b for _,b,_ in v]
        out[f'rho{rho}_n{n}']=dict(mean=per.mean(),sd=per.std(),min=per.min(),max=per.max(),signs=sorted(set(map(float,sg))))
        print(f'spread {rho:.1f} points {n:2d}: retention/crossing {per.mean():.3f} ± {per.std():.3f} [{per.min():.3f},{per.max():.3f}] 8-lap sign {set(sg)}')
# what the readout feels: steady gain with injection .25 at matched retention changes too
json.dump(out,open(__import__('pathlib').Path(__file__).resolve().parent/'results'/'seam_density.json','w'),indent=1)
# how often does a sampled seam land outside the replay working window (.725 <= r < .80) found in sweep?
print('--- share of built seams outside the window .725-.80 (200 builds each)')
win={}
for rho in (.1,.2,.3,.5):
    for n in (4,8,16,24):
        per=np.array([retention(n,rho,rng)[0] for _ in range(200)])
        lo=(per<.725).mean(); hi=(per>=.8).mean()
        win[f'rho{rho}_n{n}']=dict(lose_food=lo,fooled=hi)
        print(f'spread {rho} points {n}: below .725 {lo:.0%}, at/above .80 {hi:.0%}')
json.dump(dict(per_build=out,window=win),open(__import__('pathlib').Path(__file__).resolve().parent/'results'/'seam_density.json','w'),indent=1)
