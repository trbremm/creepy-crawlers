"""Paired simulated movements. Only the examiner knows the interventions."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import random
import subprocess
from mendel import inquiry
from .chronos import ROOT
from .chronos_score import score

WINDOW=1152
WORLDS=['healthy','loss','substitute','all','switch','taps']


def study(seed,lags):
    board=inquiry.grow(inquiry.write())
    horizon=board['sync']['depth']+2*board['sync']['transit']+board['inquiry']['deadline']
    rng=random.Random(seed)
    noise=[[rng.uniform(-.0365,.0365) for _ in range(8)] for _ in range(2*WINDOW+horizon)]
    opts=dict(board=board,seed=seed,lags=lags,window=WINDOW,noise=noise,worlds=WORLDS,split=True)
    files=['pandora/inquiry.mjs']+['volumes/'+n+'.mjs' for n in
           ['voice','reafference','proprioception','synchrony','inquiry']]
    report=json.loads(subprocess.check_output(
        ['node','--permission',*['--allow-fs-read='+f for f in files],files[0]],
        input=json.dumps(opts,allow_nan=False).encode(),cwd=ROOT,timeout=420))
    for world,arms in report['results'].items():
        def dose(mode):
            return sorted((t<WINDOW,k) for t,k in arms[mode]['probes'])
        if dose('live')!=dose('replay'):
            raise ValueError('dose drift')
        for arm,row in arms.items():
            row['score']=score(row['truth'],sorted(row['reports']),horizon,0)
        print(seed,world,[(arm,len(r['probes']),r['score']['hits'],r['score']['extras'])
                          for arm,r in arms.items()],flush=True)
    return dict(seed=seed,lags=lags,horizon=horizon,**report)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--held',action='store_true')
    parser.add_argument('--out',type=Path)
    args=parser.parse_args()
    pairs=([(601,(7,3)),(607,(0,8)),(613,(2,6)),(701,(4,1)),(709,(8,6)),(719,(1,7))]
           if args.held else [(11,(2,5))])
    with ThreadPoolExecutor(3) as pool:
        rows=list(pool.map(study,*zip(*pairs)))
    if args.out:
        args.out.write_text(json.dumps(rows,allow_nan=False,separators=(',',':'))+'\n',encoding='utf8')
