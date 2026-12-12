"""Speed constancy probe (log 2026-12-12 22:35): the eye's report per drum at a held turn of +-0.2 across 64 textures. Set VEYE (drum.py) for another eye."""
import sys,numpy as np,torch; import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import drum as DR
B,T=64,160; rng=np.random.default_rng(21); D=DR.Drum(B,12,2.0,'s1',rng,noise=0.03)
d=np.full((B,T),0.2,np.float32); d[B//2:]=-0.2
F=[]; G=[]; TEX=[]
for t in range(T):
    f,v,w=D.step(np.zeros(B),d[:,t]); F.append(f); G.append(D.g.copy())
F=np.stack(F,1)[:,30:110]; G=np.stack(G,1)[:,30:110]
resp=(F*np.sign(d[:,:1])).mean(1); g=G.mean(1)
# texture image contrast: sd across columns of the texture at shift 0
con=np.array([np.std(D.g[b]*D.tex[b](0.0)) for b in range(B)])
print('response mean %.3f sd %.3f cv %.2f'%(resp.mean(),resp.std(),resp.std()/resp.mean()))
print('corr(resp, gain g) %.2f  corr(resp, image contrast) %.2f'%(np.corrcoef(resp,g)[0,1],np.corrcoef(resp,con)[0,1]))
