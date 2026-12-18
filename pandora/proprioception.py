"""Blinded receiver, counterfactual physical continuations and offline scoring."""
import argparse
import json
import random
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from mendel import proprioception
from .chronos import ROOT
from .chronos_score import score


def run(seed,**opts):
    files=['pandora/proprioception.mjs','volumes/voice.mjs',
           'volumes/reafference.mjs','volumes/proprioception.mjs']
    board=proprioception.grow(proprioception.write())
    return json.loads(subprocess.check_output(
        ['node','--permission',*['--allow-fs-read='+f for f in files],files[0]],
        input=json.dumps(dict(board=board,seed=seed,**opts),allow_nan=False).encode(),
        cwd=ROOT,timeout=180))


def measure(seed):
    early=run(seed,train=True,ticks=3000,save=True)
    state=early['end']
    ticks=1152
    def trial(**opts):
        return run(seed,start=state,ticks=ticks,**opts)
    quiet=trial()
    if not early['moves'] or not quiet['moves']:
        raise ValueError('no movement')
    mask=[int(i%2==0) for i in range(len(quiet['moves']))]
    random.Random(seed+119).shuffle(mask)
    cases=dict(hidden=dict(mask=mask),half=dict(delivery=.5,extra=.5),self={},replacement=dict(delivery=0,extra=1),blocked=dict(delivery=0),
               added=dict(extra=1),passive=dict(passive=True,taps=quiet['moves']),
               partial=dict(delivery=.25,extra=.75),small=dict(delivery=.75,extra=.25),
               mixed=dict(mixed=True),opposite=dict(extra=1,offset=4),
               weakMotor=dict(delivery=.25))
    groups={}
    for name,opts in cases.items():
        row=trial(**opts) if opts else quiet
        delta=max(abs(x-y) for a,b in zip(row['frames'],quiet['frames'],strict=True)
                  for x,y in zip(a,b,strict=True))
        if name in ('hidden','half','replacement','partial','small','passive'):
            if delta>(1e-12 if name in ('partial','small','half') else 0):
                raise ValueError(f'motion drift {name} {delta}')
            if name!='passive' and (row['moves']!=quiet['moves'] or
                    row['events']['local']['intent']!=quiet['events']['local']['intent']):
                raise ValueError('command drift '+name)
        if any(t+1>=ticks for t,k,v in row['outside']+row['moves']):
            raise ValueError('missing tail '+name)
        taps=[[t,k] for t,k,v in row['outside']]
        scores={m:{event:score(row['replaced'] if event=='replacement' else taps,
                               emitted,1,0) for event,emitted in outputs.items()}
                for m,outputs in row['events'].items()}
        groups[name]=dict(delta=delta,moves=row['moves'],taps=row['outside'],truth=row['replaced'],
                          events=row['events'],samples=row['samples'],scores=scores)
        print(seed,name,delta,len(taps),len(row['replaced']),
              [(s['hits'],s['extras']) for s in scores['local'].values()])
    ear=state['organs']['local']
    return dict(seed=seed,weights={k:ear[k]['w'] for k in ('intent','effort')},
                trainingMoves=early['moves'],trainingEvents=early['events'],groups=groups)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--held',action='store_true')
    parser.add_argument('--out',type=Path)
    args=parser.parse_args()
    with ThreadPoolExecutor(3) as pool:
        rows=list(pool.map(measure,[307,311,313,401,409,419] if args.held else [11]))
    if args.out:
        args.out.write_text(json.dumps(rows,allow_nan=False,separators=(',',':'))+'\n',encoding='utf8')
