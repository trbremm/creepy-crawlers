"""Paired blinded continuations of a growing distal receptor."""
import argparse
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from mendel import embryo
from .chronos import ROOT
from .chronos_score import score


def node(source=False, **data):
    files = (['pandora/embryo_source.mjs','volumes/voice.mjs'] if source else
             ['pandora/embryo.mjs','volumes/embryo.mjs','volumes/chronos.mjs'])
    return json.loads(subprocess.check_output(
        ['node','--permission',*['--allow-fs-read='+f for f in files],files[0]],
        input=json.dumps(data,allow_nan=False).encode(), cwd=ROOT, timeout=120))


def cases():
    yield 'silent', []
    for k in range(8):
        yield 'immediate', [[0,k,1]]
        yield 'weak', [[0,k,.7]]
        yield 'delay', [[37,k,1]]
        yield 'repeat', [[0,k,1],[24,k,1]]
        yield 'adjacent', [[0,k,1],[1,k,1]]


def test(seed, parent, pulses):
    card=embryo.write()
    g=card['parent']['pupil']
    h=card['surface']
    bank=json.loads((ROOT/f'fusion/chronos/{parent}.json').read_bytes())['model']['banks']['both']
    names,tests=map(list,zip(*cases()))
    stimuli=[dict(hits=x,internal=[]) for x in tests]
    for k in range(8):
        for z in (2,3,14):
            for simultaneous in (False,True):
                names.append(('mixed' if simultaneous else 'internal')+str(z))
                hits=[[0,k,1]] if simultaneous else []
                tests.append(hits)
                stimuli.append(dict(hits=hits,internal=[[0,k,1,z]]))
        for label,z,p in [('reverse',2,-1),('strong',2,2),('alias',1,1)]:
            names.append(label)
            tests.append([])
            stimuli.append(dict(hits=[],internal=[[19,k,p,z]]))
        names.append('offset')
        hits=[[21,k,.8]]
        tests.append(hits)
        stimuli.append(dict(hits=hits,internal=[[19,k,1,2]]))
    data=node(True,seed=seed,pulses=pulses,**embryo.grow(card),tests=stimuli)
    other=node(True,seed=seed,**embryo.grow(card),tests=[],pulses=not pulses)['front']
    front,extra=(other,data['front']) if pulses else (data['front'],other)
    early=node(mature=data['mature'],extra=extra,g=g,bank=bank,h=h,front=front,current=data['front'],rate=card['rate'],frames=data['frames'])
    states=early['states']
    emitted=node(g=g,h=h,states=states,trials=data['trials'],near=data['near'])
    reverse=node(g=g,h=h,states=states,trials=data['trials'][::-1],near=data['near'][::-1])
    totals={}
    for mode,rows in emitted.items():
        if rows!=reverse[mode][::-1]:
            raise ValueError('Replay drift '+mode)
        totals[mode]={}
        for name,hits,events in zip(names,tests,rows,strict=True):
            result=score([[t,k] for t,k,_ in hits],events,1 if 'w' in states[mode] else 64,0 if 'w' in states[mode] else 2)
            d=totals[mode].setdefault(name,dict(hits=0,extras=0,exact=0))
            for key in d:
                d[key]+=result[key]
        if mode in ('experienced','pair'):
            print(seed,pulses,mode,sum(x['exact'] for x in totals[mode].values()))
    surface={k:dict(w=v['w'],peak=v['peak']) for k,v in states.items() if 'w' in v}
    return dict(seed=seed,pulses=pulses,parent=parent,surface=surface,
                earlyEvents=early['prior'],totals=totals,emitted=emitted)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--held',action='store_true')
    parser.add_argument('--out',type=Path)
    args=parser.parse_args()
    with ThreadPoolExecutor(3) as pool:
        seeds=[211,223,227] if args.held else [11]
        parents=[101,103,107] if args.held else [11]
        rows=list(pool.map(test,seeds*2,parents*2,[False]*len(seeds)+[True]*len(seeds)))
    if args.out:
        args.out.write_text(json.dumps(rows,separators=(',',':'))+'\n',encoding='utf8')
