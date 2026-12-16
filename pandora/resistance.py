"""Matched resistance births. All action decisions are from the live volumetric worker."""
from . import seam_births as prior
from .births import (birth,measure,inputs,N,SEED,EPS,TIMES,ThreadPoolExecutor,
                     Path,sys,json,statistics,save,load,digest,distance)
from .roam import ROOT
from mendel import resistance
from functools import partial

GOAL="Let's do that. Let the resistance of each seam to changing polarity itself be deformable through experience. Run the thousand births again and see if individuality emerges."
BASE=ROOT/'frankenbolt-seams'
worker=partial(prior.worker,'resistance')


def stamp(board):
    return digest([prior.stamp(board),(ROOT/'volumes/resistance.mjs').read_text()])


def trial(call,board,i):
    initial=birth(board,i)
    start=call(board,initial,inputs(0,20))
    out=dict(id=i,axis=i%4*45,initial=digest(initial['bend']),
             first=next((measure(x) for x in start['rows'] if x['speed']>0),None),
             settled=measure(start['rows'][-1]))
    v=prior.velocity(i)
    for name,motion in [('forward',v),('reverse',[-x for x in v]),('quiet',[0,0])]:
        result=prior.expose(call,board,start['state'],motion)
        rows=result['rows']
        s=result['state']['seams']
        out[name]=dict(during=measure(rows[39]),probe=[measure(rows[39+k]) for k in TIMES],
                       changes=s['count'],reversed=[j for j,x in enumerate(s['sign']) if x<0],
                       transplant=prior.transplant(call,board,s['sign']),end=digest(result['state']),
                       resistance=s['resistance'],commands=digest([measure(x)[:2] for x in start['rows']+rows]))
    return out


def batch(args):
    board,ids=args
    with worker() as call:return [trial(call,board,i) for i in ids]


def groups(rows):
    for angle in range(0,360,45):
        yield str(angle),[r['forward' if angle<180 else 'reverse'] for r in rows if r['axis']==angle%180]
    yield 'quiet',[r['quiet'] for r in rows]


def summary(rows):
    report=prior.summary(rows)
    report['within']={}
    for name,group in groups(rows):
        if not group:continue
        spread=[]
        for j in range(len(TIMES)):
            a=[r['probe'][j][2] for r in group if r['probe'][j][0]]
            origin=a[0] if a else 0
            points=[(x-origin+180)%360-180 for x in a]
            spread.append(max(points)-min(points) if points else None)
        report['within'][name]=dict(n=len(group),maps=len({tuple(r['reversed']) for r in group}),
             commands=len({r['commands'] for r in group}),spread=spread,
             resistance_spread=max(max(xs)-min(xs) for xs in zip(*(r['resistance'] for r in group))),
             final_commands=sorted({tuple(r['probe'][-1][:2]) for r in group},key=str))
        report['within'][name]['final_commands']=[list(x) for x in report['within'][name]['final_commands']]
    return report


def grow(request,folder):
    if request!=GOAL:raise ValueError(GOAL)
    p=Path(folder)
    p.mkdir(parents=True,exist_ok=False)
    gene=resistance.write()
    board=resistance.grow(gene)
    save(p/'request.json',dict(request=request,operation='pandora/resistance.py',gene=gene,brain=stamp(board),
                                births=N,seed=SEED,epsilon=EPS))
    rows=[]
    with ThreadPoolExecutor(max_workers=5) as pool,(p/'births.jsonl').open('x') as out:
        for chunk in pool.map(batch,[(board,range(i,i+20)) for i in range(0,N,20)]):
            for row in chunk:print(json.dumps(row,allow_nan=False),file=out)
            out.flush()
            rows.extend(chunk)
            if len(rows)%100==0:print(len(rows),[len({r['commands'] for r in g}) for _,g in groups(rows)],file=sys.stderr,flush=True)
    save(p/'summary.json',summary(rows))
    return verify(p)


def verify(folder):
    p=Path(folder)
    cfg=load(p/'request.json')
    board=resistance.grow(cfg['gene'])
    assert cfg==dict(request=GOAL,operation='pandora/resistance.py',gene=resistance.write(),brain=stamp(board),
                     births=N,seed=SEED,epsilon=EPS)
    rows=[json.loads(line) for line in (p/'births.jsonl').read_text().splitlines()]
    old=[json.loads(line) for line in (BASE/'births.jsonl').read_text().splitlines()]
    assert len(rows)==len(old)==len(set(r['initial'] for r in rows))==N
    assert all(r['id']==i and r['initial']==old[i]['initial']==digest(birth(board,i)['bend']) for i,r in enumerate(rows))
    ids=[0,1,2,3,499,999]
    assert batch((board,ids))==[rows[i] for i in ids]
    report=summary(rows)
    assert report==load(p/'summary.json')
    return dict(n=N,pair=report['pairs'][-1],groups=report['within'])

