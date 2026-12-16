"""Pandora's offline cloud lab. No hardware entry point."""
from pathlib import Path
from statistics import mean
import math
from mendel import hypercloud as dna
from .effort import ROOT,load,save,read_state,rows,worker,digest,encode,gap,reconnect
from . import effort
from .roam import write_state

GOAL="Build it"
BASE=ROOT/'frankenbolt-effort'


def cards():
    out={}
    for name,pair,force in [('soft',False,1.6),('strong',False,2.4),('pair',True,2.4)]:
        gene=dna.write(pair)
        gene['material']['restoring']=force
        out[name]=gene
    return out


def stamp():
    return digest([effort.stamp(),*( (ROOT/path).read_text(encoding='utf-8-sig') for path in
        ('volumes/hypercloud.mjs','volumes/effort.mjs','mendel/hypercloud.py'))])


def grow(request,folder):
    if request!=GOAL:raise ValueError(GOAL)
    p=Path(folder)
    p.mkdir(exist_ok=False)
    _,parent=effort.prepare(BASE)
    save(p/'parent.json',parent)
    save(p/'request.json',dict(request=request,scope='Frankenbolt causal hypervolume cloud and paired planar test',
        operation='pandora/hypercloud.py',genes=cards(),source=stamp(),parent=parent['checksum']))
    return verify(p)


def prepare(p):
    cfg=load(p/'request.json')
    parent=read_state(p/'parent.json',dna.effort.prior.grow(dna.effort.prior.write()))
    if (cfg['request']!=GOAL or cfg['source']!=stamp() or cfg['genes']!=cards()
            or cfg['parent']!=parent['checksum']):raise ValueError('incompatible cloud')
    return {k:dna.grow(g) for k,g in cfg['genes'].items()},reconnect(parent['state'])


def trace(i):
    return [r['sample'] for r in rows(BASE/f'run-{i}/window-01.jsonl')[1:]]


def pulse(side=1,dt=.1,seconds=61):
    return [dict(t=i*dt,light=0,ports={},velocity=[0,.04*side if i*dt<1 else 0])
            for i in range(round(seconds/dt))]


def verify(folder):
    p=Path(folder)
    boards,start=prepare(p)
    b=boards['strong']
    data=trace(1)[:80]
    probe=pulse(seconds=8)
    path=p/'checkpoint.json'
    with worker('hypercloud') as run:
        full=run(b,start,data)
        part=run(b,start,data[:39])
        assert part['rows']==full['rows'][:39]
        if not path.exists():write_state(path,b,part['state'],load(p/'request.json')['parent'])
        old=run(b,start,data,bypass=True)
        pair=run(boards['pair'],None,probe)
        first=run(boards['pair'],None,probe[:39])
        assert all(r['speed']==0 for r in run(b,start,data,motor=True)['rows'])
        assert all(r['cloud']['mean']==0 for r in run(b,start,data,lockShape=True)['rows'])
    with worker('hypercloud') as run:
        saved=read_state(path,b)['state']
        assert saved==part['state']
        back=run(b,saved,data[39:])
        assert back['rows']==full['rows'][39:] and back['state']==full['state']
        both=run(boards['pair'],first['state'],probe[39:])
        assert both['rows']==pair['rows'][39:] and both['state']==pair['state']
    with worker('effort') as run:
        ref=run(dna.effort.grow(dna.effort.write()),start,data)
        assert all(all(x[k]==v for k,v in y.items()) for x,y in zip(old['rows'],ref['rows']))
        assert {k:v for k,v in old['state'].items() if k!='cloud'}==ref['state']
    return dict(causal_prefix=True,original_exact=True,restart=True,paired_restart=True,
                motor_cut=True,shape_lock=True,volumes=len(b['bonds']),attempted_connections=0)


def stats(rr):
    angles=[encode(r,0)[1] for r in rr if encode(r,0)[0]]
    return dict(powered=len(angles),turn_deg=round(sum(gap(x,y) for x,y in zip(angles,angles[1:])),2),
                spread=round(1-abs(sum(complex(math.cos(math.radians(a)),math.sin(math.radians(a)))
                    for a in angles))/len(angles),4) if angles else None)


def simulated(run,b,cut,steps=250,initial=None,wall=False):
    # Point mass, tangent slip along box walls. No position or wall sensor goes to the brain.
    pos=[.12 if wall else 0.,0.]
    v=[0.,0.]
    applied=[0.,0.]
    out=[]
    for i in range(steps):
        sample=dict(t=i/10,light=35,velocity=v,ports=dict(velocity=v,speed=[math.hypot(*v)],applied_roll=applied))
        r=run(b if i==0 else None,initial if i==0 else None,[sample],**cut)['rows'][0]
        motor,angle,cmd=encode(r,0)
        applied=[cmd['speed']*f(cmd['heading']) for f in (math.cos,math.sin)]
        dest=[max(-limit,min(limit,x+.1*(.6*u+.4*4*a))) for x,u,a,limit in zip(pos,v,applied,[.12,.07])]
        v=[(y-x)*10 for x,y in zip(pos,dest)]
        pos=dest
        out.append(dict(t=sample['t'],pos=pos,speed=math.hypot(*v),requested=[r['speed'],r['heading']],
                        applied=[motor,angle]))
    return out

