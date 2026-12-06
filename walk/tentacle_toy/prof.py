import sys, json, re, numpy as np; sys.path.insert(0,'.'); import tentacle as tt
base=json.load(open('web/tent.json'))
P={'now':(1.5,1.5),'scaffold3':(3.0,1.5),'scaffold5':(5.0,1.5),'flat3':(3.0,3.0)}
out={}
for name,(gb,gt) in P.items():
    xs={}
    for n in ('8','16'):
        x=base['xml'][n]; N=int(n); s,_=tt.hold(N, tt.LENGTH/N)
        for k in range(N):
            g=(gb+(gt-gb)*k/(N-1))*s[k]
            x=re.sub(rf'<motor name="m{k}" joint="j{k}" gear="[^"]+"', f'<motor name="m{k}" joint="j{k}" gear="{g:.6g}"', x)
        xs[n]=x
    out[name]=xs
json.dump(out,open('prof.json','w')); print('ok')
