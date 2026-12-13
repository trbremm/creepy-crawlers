"""Rung 5a check: does each column of the old/new medulla carry LOCAL motion? corr of (column - eye mean) with true (local - mean) slide, localmed scenes, 2x."""
import sys,os; sys.path.insert(0,'vision'); os.environ['DERIV']='0'
import numpy as np, torch, localmed as LM, eye as E, stack as SK
torch.set_num_threads(1)
for s in (1,5,6):
  out={}
  for name in (f'gmed_port_s{s}_c13', f'gmed_local_s{s}'):
    pl=E.load('glam_s2',2); med=E.load(name,s); rng=np.random.default_rng(99); L=[];Lw=[]
    for k in range(4):
      x,y,fresh=LM.scenes(32,rng)
      with torch.no_grad(): o=SK.Stack([pl,med],12,2.0,rng,[False,True]).run(x[...,None],E.W2.NOISE)[:,:,1]
      mk=(1-fresh)[...,None]
      fig=(y-y.mean(-1,keepdim=True)).abs()>1e-3  # columns where target differs from mean
      L.append((((o-y)**2)*mk).sum()/(mk.sum()*12))
      # local part: correlation of (o - mean o) with (y - mean y)
      a=(o-o.mean(-1,keepdim=True))*mk; b=(y-y.mean(-1,keepdim=True))*mk
      Lw.append(((a*b).sum()/((a*a).sum().sqrt()*(b*b).sum().sqrt())).item())
    out[name]=(round(float(np.mean(L)),4), round(float(np.mean(Lw)),3))
  print(s,out,flush=True)
