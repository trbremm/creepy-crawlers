"""Check the actuator transform and the independent odometry stream."""
from .drift import ROOT,rows,encode,math,save,prepare,worker
from sphero.hardware import planar
from sphero.drift_trial import quarter
import cmath

p=ROOT/'frankenbolt-drift'
def audit(i):
    header,*a=rows(p/f'run-{i}/window-01.jsonl')
    angle=header.get('clockwise',0)
    assert angle==(90 if i==3 else 0)
    powered=[]
    path=[0j]
    v0=0j
    t0=0
    for j,r in enumerate(a):
        s=r['sample']
        v=complex(*planar(r['raw']['velocity']))
        assert abs(v*(1j if angle else 1)-complex(*s['velocity']))<1e-10
        path.append(path[-1]+(s['t']-t0)*(v+v0)/2)
        t0,v0=s['t'],v
        if j:
            u=complex(*a[j-1]['feedback']['applied_roll'])
            assert abs(u*(1j if angle else 1)-complex(*s['ports']['applied_roll']))<1e-10
        if r['motor']:
            speed,bearing,_=encode(r['intent'],0)
            assert speed==r['motor'] and (bearing+angle)%360==r['angle']
            powered.append(r['angle'])
    z=sum(cmath.exp(1j*math.radians(x)) for x in powered)/len(powered)
    return dict(powered=len(powered),reversals=sum(math.cos(math.radians(x-y))<0 for x,y in zip(powered,powered[1:])),
                concentration=abs(z),net=abs(path[-1]),furthest=max(map(abs,path)),
                local_net_bearing=(-math.degrees(cmath.phase(path[-1])))%360)


if __name__=='__main__':
    report=[audit(i) for i in [1,2,3]]
    print(report)
    save(p/'rotation.json',report)

