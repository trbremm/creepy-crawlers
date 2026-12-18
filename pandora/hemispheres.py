"""Offline paired bodies. Only measured packet fields enter the living sheets."""
from contextlib import contextmanager
import json
import math
import subprocess

from mendel import hemispheres
from .chronos import ROOT
from .compass import Arena,practice


@contextmanager
def worker():
    p=subprocess.Popen(['node','pandora/hemispheres.mjs'],cwd=ROOT,
                       stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    def request(**data):
        print(json.dumps(data,allow_nan=False),file=p.stdin,flush=True)
        return json.loads(p.stdout.readline())
    try:
        yield request
    finally:
        p.stdin.close()
        p.wait()
        p.stdout.close()


def study():
    board=hemispheres.grow(hemispheres.write())
    return dict(board=board,practice=[practice(board['body'],k) for k in ('yin','yang')])


def trial(call,config,body,seed,arm,frames=450):
    arena=Arena(body,seed)
    call(**config,cut={key:True for key in arm.split('+')})
    cmd=dict(speed=0.,heading=0.)
    actions=[]
    conflicts=[0,0]
    changed=0
    returns=0
    travel=0.
    strength=[0.,0.]
    queries=0
    for i in range(frames):
        dt=arena.rng.uniform(.09,.13 if body=='yin' else .11)
        sample=arena.advance(cmd,dt)
        travel+=math.hypot(*arena.v)*dt
        cmd=call(sample=sample)
        wave=cmd.pop('wave',None)
        if wave:
            strength[0]+=wave['common']**2
            strength[1]+=wave['opposed']**2
        v=cmd.pop('vote')
        if not v:
            continue
        queries+=1
        changed+=v['joint']!=v['equal']
        returns+=v['joint']!=v.get('without',v['joint'])
        if len(set(v['private']))>1:
            for j,a in enumerate(v['private']):
                conflicts[j]+=a==v['joint']
        if 'angles' in v:
            def diff(a,b):
                return round(abs(math.degrees(math.remainder(a-b,math.tau))),2)
            a,b=v['angles']
            actions.append(dict(frame=i,apart=diff(a,b),change=diff(cmd['heading'],v['equalHeading']),
                                gain=[round(g,4) for g in v['gain']],heading=round(math.degrees(cmd['heading']),3)))
    leaders=[int(a['gain'][0]<a['gain'][1]) for a in actions if abs(a['gain'][0]-a['gain'][1])>.01]
    extra=dict(returns=returns) if 'rebid' in arm else {}
    if wave:
        extra['rms']=[math.sqrt(v/frames) for v in strength]
    return dict(body=body,seed=seed,arm=arm,queries=queries,conflictWins=conflicts,**extra,
                changed=changed,rolls=len(actions),shifts=sum(a['change']>5 for a in actions),
                switches=sum(x!=y for x,y in zip(leaders,leaders[1:])),travel=round(travel,3),
                actions=actions)


def run(rebid=False,separate=False):
    config=study()
    with worker() as call:
        if separate:
            for arm in ('parallel','shared','rebid+swap'):
                yield trial(call,config,'yin',71,arm)
            return
        for body in ('yin','yang'):
            for seed in (71,83,97):
                for arm in (('rebid',) if rebid else ('live','fixed','swap','copy')):
                    yield trial(call,config,body,seed,arm)


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--rebid',action='store_true')
    parser.add_argument('--separate',action='store_true')
    for row in run(**vars(parser.parse_args())):
        print(json.dumps(row,separators=(',',':')),flush=True)
