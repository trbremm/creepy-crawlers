import os,sys,math,numpy as np,torch
os.environ['PORT']='ring'; os.environ['CODE']='rot'; sys.path.insert(0,'ribbon'); import fieldport as F
a=F.load('field_rot_body_s2_ring',2); b=F.load('field_rot_invert_s3_ring',3)
kinds,jobs=F.layout([(0,6,'body'),(1,6,'invert')],True); T=len(kinds)+F.WARM+F.TAIL
P,ph,clock=F.make_clock(32,T,np.random.default_rng(3)); out=F.run_t([a,b],kinds,clock,T)
pi=kinds.index('port'); t0=pi+F.WARM
for k in (pi-1,pi,pi+1,pi+6):
    m=out[:,t0:,k]; amp=m.norm(dim=-1).median(); ang=torch.atan2(m[...,1],m[...,0])
    ref=torch.atan2(out[:,t0:,pi-1,1],out[:,t0:,pi-1,0]); d=torch.remainder(ang-ref+math.pi,2*math.pi)-math.pi
    print(f'slice {k} ({kinds[k]}): arrow length {amp:.2f}, angle vs slice before port: mean {d.mean()*180/math.pi:+.0f} deg, sd {d.std()*180/math.pi:.0f}')
