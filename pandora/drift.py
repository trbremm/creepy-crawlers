"""Offline admission and hidden-force tests for T1."""
from pathlib import Path
import math,statistics,sys
from mendel import drift as dna
from . import hypercloud
from .hypercloud import load,save,ROOT,digest,rows,worker,encode,trace
from .roam import read_state

GOAL="Let's do that. Let Frankenbolt discover for himself which way is downhill and how to negotiate the slope without us telling him. Run it on T1."


def stamp():
    return digest([hypercloud.stamp(),(ROOT/'volumes/drift.mjs').read_text(encoding='utf-8-sig')])


def grow(request,folder):
    if request!=GOAL:raise ValueError(GOAL)
    p=Path(folder)
    p.mkdir(exist_ok=False)
    save(p/'request.json',dict(operation='pandora/drift.py',request=request,source=stamp(),gene=dna.write()))
    return verify(p)


def prepare(p):
    cfg=load(p/'request.json')
    if cfg['request']!=GOAL or cfg['source']!=stamp():raise ValueError('changed experiment')
    return dna.grow(cfg['gene'])


def verify(folder):
    b=prepare(Path(folder))
    samples=trace(1)[:90]
    with worker('drift') as run:
        full=run(b,None,samples)
        a=run(b,None,samples[:53])
        muted=run(b,None,samples,noRead=True)
        for missing in ('velocity','applied_roll'):
            seq=[dict(x,ports={k:v for k,v in x['ports'].items() if k!=missing}) for x in samples]
            assert run(b,None,seq)['state']['drift']['count']==0
        assert run(b,None,samples,noLearn=True)['state']['drift']['count']==0
        assert all(x['speed']==0 for x in run(b,None,samples,motor=True)['rows'])
    with worker('drift') as run:
        z=run(b,a['state'],samples[53:])
        assert a['rows']+z['rows']==full['rows'] and z['state']==full['state']
    with worker('hypercloud') as run:
        ref=run(dna.hypercloud.grow(dna.hypercloud.write()),None,samples)
        assert all(encode(x,0)==encode(y,0) for x,y in zip(muted['rows'],ref['rows']))
    return dict(restart=True,original_commands=True,port_cuts=True,net_attempts=0)


def world(run,b,force,cut=False,sensor=False):
    v=[0.,0.]
    applied=[0.,0.]
    errors=[]
    speed=[]
    for i in range(250):
        sample=dict(t=i/10,light=20,velocity=v,ports=dict(velocity=v,speed=[math.hypot(*v)],applied_roll=applied))
        x=run(b if i==0 else None,None,[sample],noRead=cut)['rows'][0]
        u=x['terrain']
        applied=[encode(x,0)[2]['speed']*f(encode(x,0)[2]['heading']) for f in (math.cos,math.sin)]
        nominal=encode(dict(zip(('speed','heading'),u['unloaded'])),0)[2]
        desired=[3*nominal['speed']*f(nominal['heading']) for f in (math.cos,math.sin)]
        actual=[3*a+(0 if sensor else w) for a,w in zip(applied,force)]
        v=[a+(w if sensor else 0) for a,w in zip(actual,force)]
        if i>=125:
            errors.append(math.dist(desired,actual))
            speed.append(math.hypot(*actual))
    return dict(force=force,estimate=u['drift'],error=statistics.mean(errors),speed=statistics.mean(speed))


def simulate(p):
    b=prepare(p)
    with worker('drift') as run:
        report={}
        for angle in [None,0,90,180,270]:
            force=[.012*f(math.radians(angle)) if angle is not None else 0 for f in (math.cos,math.sin)]
            report[str(angle)]=[world(run,b,force,cut) for cut in (False,True)]
            print(angle,report[str(angle)],flush=True)
        report['sensor']=world(run,b,[.012,0],sensor=True)
    save(p/'synthetic.json',report)


if __name__=='__main__':simulate(Path(sys.argv[1]))
