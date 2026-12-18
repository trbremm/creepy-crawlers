"""Budgeted inquiry with the same physical receiver and an external examiner."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import random
import subprocess
from pathlib import Path
from mendel import value
from .chronos import ROOT


def lessons():
    rows=json.loads((ROOT/'fusion/inquiry/held.json').read_bytes())
    return [[[t,int(v)] for t,k,p,v in row['results'][name]['live']['answers']]
            for row in rows if row['seed'] in (601,607,613)
            for name in ('loss','substitute','switch')]


def score(row,card):
    actual={(t+28,k) for t,k in row['truth']}
    choices={(t,k):v for t,k,v in row['decisions']}
    errors=sum((key in actual)!=outcome for key,outcome in choices.items() if outcome is not None)
    errors+=len(actual-choices.keys())
    wait=len(row['abstain'])
    used=len(row['probes'])
    if used>card['budget']:
        raise ValueError('overspent')
    return dict(errors=errors,unknown=wait,used=used,correct=len(choices.keys()|actual)-wait-errors,
                loss=round(errors+wait*card['unknown']+used*card['cost'],4))


def study(seed,lags,stress=False):
    card=value.write()
    if stress:
        card=value.write('long')
    board=value.grow(card)
    rng=random.Random(seed)
    window=2304 if stress else 1152
    opts=dict(board=board,seed=seed,lags=lags,window=window,lessons=lessons(),
              noise=[[rng.uniform(-.0365,.0365) for _ in range(8)] for _ in range(window+28)],
              worlds=['healthy','loss','substitute','switch','all'],
              modes=['live','early','spaced','none','cut','shuffle','two','censored'])
    files=['pandora/value.mjs']+['volumes/'+n+'.mjs' for n in
           ['voice','reafference','proprioception','synchrony','inquiry','value']]
    report=json.loads(subprocess.check_output(
        ['node','--permission',*['--allow-fs-read='+f for f in files],files[0]],
        input=json.dumps(opts,allow_nan=False).encode(),cwd=ROOT,timeout=420))
    print(seed,report['cells'])
    for world,arms in report['results'].items():
        for arm,row in arms.items():
            row['score']=score(row,card)
        if sorted(k for t,k in arms['live']['probes'])!=sorted(k for t,k in arms['shuffle']['probes']):
            raise ValueError('dose drift')
        print(seed,world,arms['live']['score'],[row['score']['loss'] for row in arms.values()],flush=True)
    return dict(seed=seed,lags=lags,**report)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--stress',action='store_true')
    parser.add_argument('--held',action='store_true')
    parser.add_argument('--out',type=Path)
    args=parser.parse_args()
    pairs=([(811,(2,6)),(821,(8,0)),(823,(5,3))] if args.held else [(11,(2,5))])
    if args.stress:
        pairs=[(907,(2,7),True),(911,(8,4),True),(919,(3,6),True)]
    with ThreadPoolExecutor(3) as pool:
        rows=list(pool.map(study,*zip(*pairs)))
    if args.out:
        args.out.write_text(json.dumps(rows,allow_nan=False,separators=(',',':'))+'\n',encoding='utf8')
