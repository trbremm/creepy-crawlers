"""Matched trials and offline verification. No hardware calls."""
from pathlib import Path
import math
from mendel import effort as dna
from .critical_stream import fingerprint,worker,ROOT,rows,save,load,read_state,reconnect,digest
from sphero.roam import encode

GOAL="Let's do that. Let persistent unsuccessful movement destabilise his preference through deformation itself, without us telling him to change direction. Run it in the shoebox. Keep experimenting over and over until you understand this and can use in our favor. It's risk free in the box"
BASE=ROOT/'frankenbolt-box/settled'
ORDER=[True,False,False,True]


def stamp():
    return digest([fingerprint(dna.grow(dna.write(i))) for i in [True,False]]+
                  [(ROOT/'volumes/effort.mjs').read_text(encoding='utf-8-sig')])


def grow(request,folder):
    if request!=GOAL:raise ValueError(GOAL)
    p=Path(folder)
    p.mkdir(exist_ok=False)
    parent=read_state(BASE/'window-01.json',dna.prior.grow(dna.prior.write()))
    save(p/'parent.json',parent)
    save(p/'request.json',dict(request=request,operation='pandora/effort.py',stamp=stamp(),
         parent=parent['checksum'],genes=[dna.write(i) for i in ORDER]))
    return verify(p)


def prepare(p):
    cfg=load(p/'request.json')
    parent=read_state(p/'parent.json',dna.prior.grow(dna.prior.write()))
    if (cfg['request']!=GOAL or cfg['stamp']!=stamp() or cfg['parent']!=parent['checksum']
            or cfg['genes']!=[dna.write(i) for i in ORDER]):
        raise ValueError('changed experiment')
    return [dna.grow(g) for g in cfg['genes']],parent


def gap(a,b):
    return abs((a-b+180)%360-180)


def verify(folder):
    p=Path(folder)
    boards,parent=prepare(p)
    start=reconnect(parent['state'])
    seq=[r['sample'] for r in rows(BASE/'window-01.jsonl')[1:]]
    with worker('effort') as run:
        a,b=[run(board,start,seq) for board in boards[:2]]
        half=run(boards[0],start,seq[:100])
        assert run(boards[0],start,seq,disconnected=True)==b
        for key in ('velocity','applied_roll'):
            masked=[dict(s,ports={k:v for k,v in s['ports'].items() if k!=key}) for s in seq]
            assert run(boards[0],start,masked)==run(boards[1],start,masked)
    with worker('effort') as run:
        rest=run(boards[0],half['state'],seq[100:])
        assert half['rows']+rest['rows']==a['rows'] and rest['state']==a['state']
    with worker('critical_stream') as run:
        ref=run(dna.prior.grow(dna.prior.write()),start,seq)
        assert ref['state']==b['state'] and all(all(y[k]==v for k,v in x.items()) for x,y in zip(ref['rows'],b['rows']))
    out=dict(restart=True,control=True,missing_ports=True)
    for name,r in zip(('active','previous'),(a,b)):
        out[name]=[encode(x,0)[:2] for x in r['rows'][-50::5]]
    return out

