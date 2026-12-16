"""Matched forks of the validated T1 ring brain. No hardware entry point."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import math,json,random,statistics,sys
from mendel import rings
from sphero.roam import brain,encode
from .roam import load,save,digest,signature

GOAL="Let's do that. Birth a thousand Frankenbolts with microscopic differences in their initial deformation and see if experience can reshape their preferences. Run it."
N=1000
SEED=16122026
EPS=1e-6
TIMES=(1,10,30,100,200)


def birth(board,i):
    rng=random.Random(SEED+i)
    return dict(time=None,light=None,bend=[rng.uniform(-EPS,EPS) for _ in board['bonds']],
                activity=[0]*board['part']['weights']['n'],familiar=[0]*len(board['bonds']))


def inputs(first,n,v=(0.,0.)):
    return [dict(t=i/10,light=0,velocity=v,ports={}) for i in range(first,first+n)]


def measure(row):
    speed,angle,_=encode(row,0)
    return [speed,angle if speed else None,(-math.degrees(row['heading']))%360]


def branch(call,board,state,v,cut=False):
    result=call(dict(board=board,saved=state,cut=dict(rings=cut),
                     samples=inputs(20,40,v)+inputs(60,200)),10)
    r=result['rows']
    return dict(during=measure(r[39]),probe=[measure(r[39+k]) for k in TIMES],
                final_ring=[round(statistics.mean(r[-1]['memory'][i:i+6]),6) for i in (0,6)],
                end=digest(result['state']))


def trial(call,board,i):
    initial=birth(board,i)
    start=call(dict(board=board,saved=initial,samples=inputs(0,20)),10)
    angle=(i%4)*45
    v=[round(.05*math.cos(math.radians(angle)),14),round(-.05*math.sin(math.radians(angle)),14)]
    out=dict(id=i,axis=angle,initial=digest(initial['bend']),
             first=next((measure(x) for x in start['rows'] if x['speed']>0),None),
             settled=measure(start['rows'][-1]))
    for key,velocity in [('forward',v),('reverse',[-x for x in v]),('quiet',[0,0])]:
        out[key]=branch(call,board,start['state'],velocity)
    return out


def batch(args):
    board,ids=args
    with brain() as call:
        return [trial(call,board,i) for i in ids]


def distance(a,b):
    return abs((a-b+180)%360-180)


def summarize(rows):
    report={}
    for key in ('first','settled','quiet'):
        values=[r[key] if key!='quiet' else r[key]['probe'][-1] for r in rows]
        moving=[v for v in values if v and v[0]]
        report[key]=dict(moving=len(moving),headings=sorted(set(v[1] for v in moving)),
                         raw_range=[min(v[2] for v in moving),max(v[2] for v in moving)] if moving else None)
    pairs=[]
    for j,k in enumerate(TIMES):
        a,b=([r[arm]['probe'][j] for r in rows] for arm in ('forward','reverse'))
        ang=[distance(x[2],y[2]) for x,y in zip(a,b) if x[0] and y[0]]
        pairs.append(dict(seconds=k/10,both_moving=len(ang),changed=sum(x[:2]!=y[:2] for x,y in zip(a,b)),
            brake_split=sum(bool(x[0])!=bool(y[0]) for x,y in zip(a,b)),
            median_deg=statistics.median(ang) if ang else None,max_deg=max(ang,default=None),
            over_10=sum(d>=10 for d in ang)))
    report['pairs']=pairs
    return report


def grow(request,folder):
    if request!=GOAL:raise ValueError(GOAL)
    p=Path(folder)
    p.mkdir(parents=True,exist_ok=False)
    gene=rings.write()
    board=rings.grow(gene)
    save(p/'request.json',dict(request=request,operation='pandora/births.py',gene=gene,brain=signature(board),
                                births=N,seed=SEED,epsilon=EPS))
    rows=[]
    with ThreadPoolExecutor(max_workers=5) as pool,(p/'births.jsonl').open('x') as out:
        for chunk in pool.map(batch,[(board,range(i,i+20)) for i in range(0,N,20)]):
            for row in chunk:print(json.dumps(row,allow_nan=False),file=out)
            out.flush()
            rows.extend(chunk)
            if len(rows)%100==0:print(len(rows),summarize(rows)['pairs'][-1],file=sys.stderr,flush=True)
    save(p/'summary.json',summarize(rows))
    return verify(p)


def verify(folder):
    p=Path(folder)
    cfg=load(p/'request.json')
    board=rings.grow(cfg['gene'])
    assert cfg['brain']==signature(board) and cfg['request']==GOAL
    rows=[json.loads(line) for line in (p/'births.jsonl').read_text().splitlines()]
    assert len(rows)==len(set(r['initial'] for r in rows))==N
    assert all(r['id']==i and r['initial']==digest(birth(board,i)['bend']) for i,r in enumerate(rows))
    ids=[0,1,2,3,499,999]
    assert batch((board,ids))==[rows[i] for i in ids]
    report=summarize(rows)
    assert report==load(p/'summary.json')
    return report

