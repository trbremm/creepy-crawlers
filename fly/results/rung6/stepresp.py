import sys, os, numpy as np, torch
sys.path.insert(0,'library'); sys.path.insert(0,'.')
import density as DN, lib
for name in ['follow_chain_avg_s1','copyrot_avg_s1','copyrot_avg_s2','copyrot_avg_s3']:
  for m in [1.0]:
    st=DN.DenseStrip([None, lib.load(name), lib.load(name)], m, True, np.random.default_rng(1)); h=st.zeros(3)
    xs=[0.1,0.2,0.5]; ys=[]
    with torch.no_grad():
      for t in range(30):
        f=torch.tensor([[x,0.0] for x in xs],dtype=torch.float32)[:,None]
        h,ar=st.step(h,f); ys.append(ar[:,1,0].numpy())
    ys=np.array(ys)
    print(name, 'y@1,3,5,10,30 / x', [list(np.round(ys[t]/np.array(xs),2)) for t in [0,2,4,9,29]])
