"""Blinded channel experiment on matched physical histories."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import random
import subprocess
from mendel import synchrony
from .chronos import ROOT
from .chronos_score import score
from .proprioception import run

MODES=['adaptive','off','frozen']
WINDOW=1152


def listen(streams,initial=None,practice=False,modes=MODES):
    files=['pandora/synchrony.mjs','volumes/synchrony.mjs','volumes/proprioception.mjs',
           'volumes/reafference.mjs']
    board=synchrony.grow(synchrony.write())
    opts=dict(streams=streams,initial=initial,practice=practice,modes=modes,
              board=dict(g=board['g'],sync=board['sync']))
    return json.loads(subprocess.check_output(
        ['node','--permission',*['--allow-fs-read='+f for f in files],files[0]],
        input=json.dumps(opts,allow_nan=False).encode(),cwd=ROOT,timeout=180))


def physical(row):
    x=row['frames']
    effort=[[0]*8 for _ in x]
    command=[[0]*8 for _ in x]
    for t,p,_ in row['samples']:
        effort[t]=p
    for t,k,v in row['moves']:
        command[t][k]=v
    return list(zip(x,effort,command))


def mount(samples):
    board=synchrony.grow(synchrony.write())
    files=['pandora/synchrony_mount.mjs','volumes/voice.mjs']
    data=dict(mesh=board['mesh'],sites=board['sites'],commands=[c for _,_,c in samples])
    rows=json.loads(subprocess.check_output(
        ['node','--permission',*['--allow-fs-read='+f for f in files],files[0]],
        input=json.dumps(data).encode(),cwd=ROOT,timeout=180))
    if any(x!=row[0] for (x,_,_),row in zip(samples,rows,strict=True)):
        raise ValueError('mount drift')
    return [row[1] for row in rows]


def channel(samples,lags,kind,seed,history=()):
    rng=random.Random(seed)
    trace=list(history)+samples
    result=[]
    for i,(_,_,motor) in enumerate(samples):
        t=i+len(history)
        a,b=lags
        fault=i<WINDOW
        if kind.startswith('shift'):
            a,b=8-a,8-b
        if kind=='jitter' and fault:
            b=rng.randrange(9)
        x=trace[t-a][0] if t>=a else [0]*16
        y=trace[t-b][1] if t>=b else [0]*8
        if 0<=i-b<WINDOW and kind in ('dead','noiseDead'):
            y=[0]*8
        if fault and kind=='blind':
            x=[0]*16
        if kind in ('noise','noiseDead','noisyAll'):
            y=[v+rng.uniform(-.0365,.0365) for v in y]
        result.append([x,y,motor])
    return result


def summarize(result,truth,latency):
    metrics=score(truth,result['events'],latency,0)
    return dict(actions=result['actions'],events=result['events'],raw=result['raw'],scores=metrics)


def measure(seed,lags):
    early=run(seed,train=True,ticks=3000,save=True)
    prior=physical(early)
    train=channel(prior,lags,'normal',seed)
    learned=listen([train],practice=True)[0]
    state={m:r['end'] for m,r in learned.items()}
    config=synchrony.write()
    wait=config['depth']+config['transit']
    latency=wait+config['transit']
    quiet=run(seed,start=early['end'],ticks=2*WINDOW+latency)
    base=physical(quiet)
    mask=[int(i%2==0) for i in range(len(quiet['moves']))]
    random.Random(seed+119).shuffle(mask)
    hidden=run(seed,start=early['end'],ticks=len(base),mask=mask)
    if hidden['frames']!=quiet['frames'] or hidden['moves']!=quiet['moves']:
        raise ValueError('changed physical trial')
    secret=physical(hidden)
    face=mount(prior+base)
    def mounted(samples,offset):
        return [(x,[v+config['mount']*u for v,u in zip(y,face[i])],c)
                for i,(x,y,c) in enumerate(samples,offset)]
    prior_m=mounted(prior,0)
    train_m=channel(prior_m,lags,'normal',seed)
    mount_modes=['mount','guarded']
    warm=listen([train_m],practice=True,modes=mount_modes)[0]
    state_m={k:v['end'] for k,v in warm.items()}
    trials={}
    silent=[(x,[0]*8 if i<WINDOW else y,c) for i,(x,y,c) in enumerate(base)]
    names=['allFirst','normal','hidden','noise','shift','shiftHidden','dead','blind','jitter','noiseDead','noisyAll']
    streams=[]
    extra=[]
    for name in names:
        masked=name in ('hidden','noise','shiftHidden')
        samples=silent if name in ('allFirst','noisyAll') else secret if masked else base
        stream=channel(samples,lags,name,seed,prior[-9:])
        streams.append(stream)
        extra.append(channel(mounted(samples,len(prior)),lags,name,seed,prior_m[-9:]))
        truth=[hit for hit in hidden['replaced'] if hit[0]<2*WINDOW] if masked else []
        if name in ('allFirst','noisyAll'):
            truth=[[t,k] for t,k,v in quiet['moves'] if t<WINDOW]
        trials[name]=dict(truth=truth)
    # Silent effort and complete replacement are exactly confounded in
    # the original sensor. Verify the matched observation before scoring.
    if channel(silent,lags,'normal',seed,prior[-9:])!=streams[names.index('dead')]:
        raise ValueError('loss and substitution diverged')
    mounted_rows=listen(extra,state_m,modes=mount_modes)
    for name,panel,additional in zip(names,listen(streams,state),mounted_rows,strict=True):
        panel.update(additional)
        trial=trials[name]
        for mode,r in panel.items():
            trial[mode]=summarize(r,trial['truth'],latency)
        a=trial['guarded']
        print(seed,name,a['scores']['hits'],a['scores']['extras'],
              [sum(not row[j] for row in a['actions']) for j in (4,5)],
              a['actions'][-1][2:])
    return dict(seed=seed,lags=lags,latency=latency,
                practice=learned['adaptive']['actions'],trials=trials)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--held',action='store_true')
    parser.add_argument('--fresh',action='store_true')
    parser.add_argument('--out',type=Path)
    args=parser.parse_args()
    pairs=([(401,(0,1)),(409,(3,6)),(419,(6,3)),(503,(1,7)),(509,(5,2)),(521,(8,0))]
           if args.held else [(11,(2,5))])
    if args.fresh:
        pairs=[(601,(7,3)),(607,(0,8)),(613,(2,6))]
    with ThreadPoolExecutor(3) as pool:
        rows=list(pool.map(measure,*zip(*pairs)))
    if args.out:
        args.out.write_text(json.dumps(rows,allow_nan=False,separators=(',',':'))+'\n',encoding='utf8')
