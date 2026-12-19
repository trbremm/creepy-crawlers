"""Offline twin sessions only. Each checkpoint holds two distinct living volumes."""
from contextlib import contextmanager
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from mendel import hemispheres
from .cord import practice,ROOT
from .compass import Arena

NAMES=('yin','yang')
REFERENCE='f9ca8a84fed566bd57707be2925643b564ac6d32'


def founder(selective=False,long=False):
    card=hemispheres.prolonged() if long else hemispheres.priority() if selective else hemispheres.lifetime()
    board=hemispheres.grow(card)
    return dict(board=board,practice=[practice(board['body'],k) for k in NAMES])


def encode(obj):
    return json.dumps(obj,sort_keys=True,allow_nan=False,separators=(',',':')).encode()


def digest(obj):
    return sha256(encode(obj)).hexdigest()


@contextmanager
def worker(config,states=None):
    p=subprocess.Popen(['node','pandora/cord_life.mjs'],cwd=ROOT,
                       stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    def call(**data):
        p.stdin.write(encode(data)+b'\n')
        p.stdin.flush()
        line=p.stdout.readline()
        if not line:
            raise RuntimeError('Offline volume stopped')
        return json.loads(line)
    try:
        call(config=config,states=states)
        yield call
    finally:
        p.stdin.close()
        p.wait()
        p.stdout.close()


def checkpoint(path,config,states,day,phase):
    data=dict(format='compass-days-1',founder=digest(config),day=day,phase=phase,
              bodies=dict(zip(NAMES,states,strict=True)))
    from uuid import uuid4
    temp=path.with_suffix('.'+uuid4().hex+'.partial')
    with temp.open('xb') as f:
        f.write(encode(dict(data=data,checksum=digest(data))))
        f.flush()
        os.fsync(f.fileno())
    try:
        os.link(temp,path)
    finally:
        temp.unlink()


def load(path,config,phase,number=None):
    packet=json.loads(path.read_bytes())
    d=packet['data']
    if (packet['checksum']!=digest(d) or d['format']!='compass-days-1' or
        d['founder']!=digest(config) or d['phase']!=phase or
        (number is not None and d['day']!=number) or set(d['bodies'])!=set(NAMES)):
        raise ValueError('Wrong or damaged twin checkpoint')
    return [d['bodies'][k] for k in NAMES]


def day(call,seed,frames,observe=None,*,response=1.,surface=None):
    arenas=[Arena(k,seed+100*i) for i,k in enumerate(NAMES)]
    # Change physical travel before generating any sensor observation.
    if not math.isfinite(response) or response<=0:
        raise ValueError('Invalid response')
    kernels=[a.kernel[:] for a in arenas]
    for arena in arenas:
        arena.kernel=[v*response for v in arena.kernel]
    commands=[dict(speed=0.,heading=0.) for _ in NAMES]
    lights=[None,None]
    pending=[None,None]
    next_write=[0.,0.]
    stats=[dict(rolls=0,travel=0.,tiles=set(),acks=0,choices=[],strokes=[]) for _ in NAMES]
    def interval(i):
        return arenas[i].rng.uniform(.09,.13 if i==0 else .11)
    due=[interval(i) for i in range(2)]
    while min(due)<=frames*.1:
        t=min(due)
        for j in range(2):
            if pending[j] and t>=pending[j][0]:
                lights[j]=pending[j][1]
                pending[j]=None
                stats[j]['acks']+=1
        samples=[None,None]
        for i,a in enumerate(arenas):
            if due[i]!=t:
                continue
            dt=t-a.t
            if surface:
                a.kernel=[v*surface(a.t) for v in kernels[i]]
            s=a.advance(commands[i],dt)
            due[i]=t+interval(i)
            stats[i]['travel']+=math.hypot(*a.v)*dt
            stats[i]['tiles'].add(tuple(math.floor(v/.05) for v in a.p))
            own,peer=lights[i] or {},lights[1-i] or {}
            s['light']=dict(panel=i==0,own=own.get('rgb'),peer=peer.get('rgb'),
                            ack=own.get('id'),displayed=own.get('line'))
            samples[i]=s
        for i,c in enumerate(call(samples=samples)):
            if c is None:
                continue
            if observe:
                observe(i,c)
            commands[i]=c
            m=stats[i]
            if c['action']=='ask':
                m['rolls']+=1
            m['choices'].append((c['action'],round(c['heading'],9)))
            ink=c['ink']
            m['strokes'].append((ink['rgb'],ink['line'] if not i else None))
            if not c['speed'] and not pending[i] and samples[i]['t']>=next_write[i]:
                t=samples[i]['t']
                if i:
                    ink=dict(id=ink['id'],rgb=ink['rgb'][:3]+[0,0,ink['rgb'][5]])
                pending[i]=(t+(.21 if i==0 else .08),ink)
                next_write[i]=t+.36
    for m,a in zip(stats,arenas):
        m.update(tiles=len(m['tiles']),travel=round(m['travel'],4),hits=a.hits,
                 choices=digest(m['choices']),strokes=digest(m['strokes']))
    return stats


def compare(config,seed,frames=320):
    with TemporaryDirectory() as d:
        path=Path(d)/'dusk.json'
        with worker(config) as w:
            first=day(w,seed,frames)
            dusk=w(save=True)
            checkpoint(path,config,dusk,1,'dusk')
            work=w(night='dream')
            expected=w(save=True)
        arms={}
        for mode in ('fresh','rest','dream','vent','block','shift'):
            with worker(config,load(path,config,'dusk')) as w:
                w(night=mode)
                dawn=w(save=True)
                if mode=='dream':
                    assert dawn==expected
                if mode=='rest':
                    rested=dawn
                if mode in ('vent','block'):
                    assert dawn==rested
                    continue
                out=Path(d)/(mode+'.json')
                checkpoint(out,config,dawn,2,'dawn')
            with worker(config,load(out,config,'dawn')) as w:
                arms[mode]=day(w,seed+1000,frames)
        return dict(seed=seed,frames=frames,first=first,work=work,arms=arms)


def inherit(config,folder):
    """Import the two preserved states once, without inventing daytime pressure."""
    manifest=json.loads((folder/'manifest.json').read_bytes())
    if manifest['revision']!=REFERENCE:
        raise ValueError('Wrong generation')
    def verified(name):
        raw=(folder/name).read_bytes()
        if sha256(raw).hexdigest()!=manifest['sha256'][name]:
            raise ValueError('Damaged reference')
        return json.loads(raw)
    old=verified('founder.json')
    expected=json.loads(encode(config))
    night=expected['board']['body']['ears'].pop('night')
    if old!=expected:
        raise ValueError('Incompatible anatomy or practice')
    states=[verified(name+'.json')['state'] for name in NAMES]
    for state in states:
        for b in state['brains']:
            b['ears']['pressure']=[0]*len(night['sites'])
    with worker(config,states) as w:
        w(night='rest')
        return w(save=True)


def specialize(config,source):
    """Add empty paired contacts to the original simulated descendants."""
    legacy=founder()
    check=json.loads(encode(config))
    check['board']['body']['ears']['night'].pop('priority')
    if digest(check)!=digest(legacy):
        raise ValueError('Incompatible anatomy')
    twins=load(source,legacy,'dawn')
    with worker(config) as w:
        empty=w(save=True)
    for twin,new in zip(twins,empty):
        for side,base in zip(twin['brains'],new['brains']):
            for cell,template in zip(side['ears']['cells'],base['ears']['cells']):
                cell['credit']=template['credit']
    return twins


def session(config,home,frames,reference=None,source=None):
    """Append one simulated day. Interrupted sleep resumes from sealed dusk."""
    home.mkdir(parents=True,exist_ok=True)
    dawns=sorted(home.glob('dawn-*.json'))
    number=len(dawns)+1
    dusk=home/f'dusk-{number:06}.json'
    dawn=home/f'dawn-{number:06}.json'
    if (reference or source) and (dawns or dusk.exists()):
        raise ValueError('Use a new folder for the preserved founders')
    if dawns and dawns[-1].name!=f'dawn-{number-1:06}.json':
        raise ValueError('Gap in the night sequence')
    stats=None
    if not dusk.exists():
        start=load(dawns[-1],config,'dawn',number-1) if dawns else (
            specialize(config,source) if source else inherit(config,reference) if reference else None)
        with worker(config,start) as w:
            stats=day(w,901+number,frames)
            checkpoint(dusk,config,w(save=True),number,'dusk')
    with worker(config,load(dusk,config,'dusk',number)) as w:
        work=w(night='dream')
        checkpoint(dawn,config,w(save=True),number,'dawn')
    return dict(day=number,stats=stats,night_change=work)


def main():
    import argparse
    from concurrent.futures import ThreadPoolExecutor
    parser=argparse.ArgumentParser(description=__doc__)
    modes=parser.add_mutually_exclusive_group(required=True)
    modes.add_argument('--compare',action='store_true')
    modes.add_argument('--home',type=Path,help='Append one simulated day outside the checkout')
    parser.add_argument('--selective',action='store_true')
    parser.add_argument('--from-dawn',type=Path,help='Branch an original simulated dawn into a new selective home')
    parser.add_argument('--reference',type=Path,help='Start a new home from preserved Cord states')
    parser.add_argument('--frames',type=int,default=320)
    args=parser.parse_args()
    if args.frames<2 or (args.compare and args.reference):
        parser.error('Use at least two ticks and keep comparison synthetic')
    if args.home and args.home.resolve().is_relative_to(ROOT.resolve()):
        parser.error('Keep living checkpoints outside Git')
    if args.from_dawn and not args.selective or args.selective and (args.reference or args.compare):
        parser.error('Use --selective --home NEW [--from-dawn OLD] for learned priority')
    c=founder(args.selective)
    if args.home:
        print(encode(session(c,args.home,args.frames,args.reference,args.from_dawn)).decode())
    if args.compare:
        with ThreadPoolExecutor(3) as pool:
            for row in pool.map(lambda seed:compare(c,seed,args.frames),(71,83,97)):
                print(encode(row).decode(),flush=True)


if __name__=='__main__':
    main()
