"""Genesis voluntary second look bench. No external chooser in native trials."""
from pathlib import Path
import json
import random
import subprocess
from mendel import seebug_look as genome
from .genesis_inquiry import fork, digest, HERE
from .bug_consequence import FILES

SEEDS=(101,211,307)
FILES_LOOK=FILES[1:]+['volumes/cajal_stop.mjs','volumes/seebug_look.mjs','pandora/seebug_look.mjs']


def run(brain,board,jobs):
    if genome.grow(board['gene'])!=board:
        raise ValueError('invalid composition')
    cmd=['node','--permission',*['--allow-fs-read='+f for f in FILES_LOOK],FILES_LOOK[-1]]
    data=json.dumps(dict(board=board,checkpoint=brain,jobs=jobs),allow_nan=False)
    results=json.loads(subprocess.check_output(cmd,cwd=HERE,input=data.encode()))
    for job,out in zip(jobs,results,strict=True):
        if not job.get('teach') and 'saved' in job:
            assert out['state']['weights']==job['saved']['weights']
        for w,r in zip(job['cases'],out['rows'],strict=True):
            assert r['prior']==w['memory'] and r['report'] in (0,1,2)
            assert abs(r['loss']-(w['fee']*r['look']+(.4 if r['report']==2 else int(r['report']!=w['truth']))))<1e-8
    return results


def panel(seed,base,sham,practice=False):
    cases=[]
    for layout in range(base,base+32):
        rng=random.Random(f'inquiry350-{seed}-{layout}')
        # Balanced first-view/memory pairs. On agreement both are right.
        # On conflict each predicts half the hidden worlds.
        for k in range(4 if practice else 2):
            code=(layout-base)*2+(k%2)
            m=(code>>1)&1
            disagree=(code>>2)&1
            truth=m^(disagree & ((code>>3)&1))
            side=((code>>4)&1) if sham else truth
            initial=m^disagree
            fee=(.05,.6)[(code&1)^(k//2)]
            cases.append(dict(layout=layout,stream=[0,4,4] if m else [0,6,6],
                              start=[rng.uniform(-.002,.002) for _ in range(8)],
                              markers=[[14.85,(2*initial-1)*rng.uniform(1.50,1.63)],
                                       [15.01,(2*side-1)*rng.uniform(.30,.34)]],
                              memory=m,truth=truth,conflict=disagree,side=side,fee=fee))
    random.Random(f'order-{seed}-{base}').shuffle(cases)
    return cases


def summary(rows,cases):
    return dict(n=len(rows),loss=round(sum(r['loss'] for r in rows),5),
        looks=sum(r['look'] for r in rows),wrong=sum(r['report'] not in (2,w['truth']) for r,w in zip(rows,cases)),
        abstain=sum(r['report']==2 for r in rows),
        fix=sum(r['look'] and r['prior']!=w['truth']==r['report'] for r,w in zip(rows,cases)),
        harm=sum(r['look'] and r['prior']==w['truth']!=r['report'] and r['report']!=2 for r,w in zip(rows,cases)),
        counts=[sum(r['look'] for w,r in zip(cases,rows) if w['fee']==f and w['conflict']==c)
                for f in (.05,.6) for c in (0,1)])


def smoke(decay=1,seeds=SEEDS,neutral=False):
    state,_=fork()
    for seed in seeds:
        board=genome.grow(genome.write(state['gene'],seed,decay,neutral))
        lessons=[panel(seed,3100,s,True) for s in (False,True)]
        taught=run(state,board,[dict(cases=q,teach=True) for q in lessons])
        dev=[panel(seed,4100,s) for s in (False,True)]
        tests=run(state,board,[dict(cases=q,saved=r['state']) for q,r in zip(dev,taught)])
        print(seed,[summary(t['rows'],q) for t,q in zip(tests,dev)],flush=True)


if __name__=='__main__':
    import sys
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--neutral',action='store_true')
    parser.add_argument('--decay',type=float,default=1.)
    parser.add_argument('seeds',type=int,nargs='*')
    args=parser.parse_args()
    smoke(args.decay,args.seeds or SEEDS,args.neutral)
