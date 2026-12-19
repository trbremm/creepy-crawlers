"""Offline twin development across changing roll responses, with private checkpoints."""
import argparse
from collections import defaultdict
from datetime import datetime
import json
from pathlib import Path
from statistics import mean

from .cord_life import ROOT,NAMES,founder,day,checkpoint,load,worker,digest,encode
from .cord_priority import score

SURFACES=(.7,1.,1.3)
ARMS=('long','short','rest')


def evaluate(config,dusk,dawns,seed,response,frames,check):
    """Fork a common held-out morning. No evaluation state re-enters development."""
    results={}
    for mode in ARMS:
        check()
        events=[[],[]]
        def observe(i,cmd):
            events[i].extend((h,e) for h,e in enumerate(cmd['outcomes']) if e)
        with worker(config,dawns[mode]) as w:
            stats=day(w,seed,frames,observe,response=response)
        for i,m in enumerate(stats):
            loss=score(events[i],dusk[i],{k:v[i] for k,v in dawns.items()},
                       config['board']['body']['ears']['motor']['rate'])
            m['wake']=loss['wake']
            m['first']=loss['sleep']
        results[mode]=stats
    return results


def cycle(config,long_config,start,n,frames,check):
    # All three test surfaces occur after each training response in nine days.
    train=SURFACES[(n-1)%3]
    test=SURFACES[((n-1)//3+(n-1))%3]
    check()
    with worker(config,start) as w:
        waking=day(w,31000+n,frames,response=train)
        dusk=w(save=True)
        w(night='dream')
        dawns={'short':w(save=True)}
    check()
    with worker(config,dusk) as w:
        w(night='rest')
        dawns['rest']=w(save=True)
    check()
    with worker(long_config,dusk) as w:
        for _ in range(18):
            check()
            w(dream=1000)
        dawns['long']=w(save=True)
    trials=evaluate(config,dusk,dawns,61000+n,test,frames,check)
    return dawns['long'],dict(day=n,train=train,test=test,waking=waking,arms=trials)


def report(rows,status):
    groups=defaultdict(list)
    for r in rows:
        for k in (r['test'],'all'):
            groups[k].append(r)
    lines=['# Compass Cord morning study','',status,'',f'Completed paired days: {len(rows)}','',
           'Only the long-sleep line continues learning. Test mornings run on copies.',
           'The surface multiplier scales travel response. Coverage counts distinct 5 cm grid cells.',
           'Comparisons share histories and are dependent. No physical robot was used.','',
           '| Body | Response | Days | Long | Short | Rest | Long wins / ties / losses vs short |',
           '|---|---|---|---|---|---|---|']
    for i,name in enumerate(NAMES):
        for factor,group in groups.items():
            vals=[[r['arms'][a][i]['tiles'] for r in group] for a in ARMS]
            diff=[x-y for x,y in zip(*vals[:2])]
            counts=[sum(x>0 for x in diff),diff.count(0),sum(x<0 for x in diff)]
            lines.append('| '+' | '.join([name,str(factor),str(len(group)),
                         *[f'{mean(v):.2f}' for v in vals],'/'.join(map(str,counts))])+' |')
    lines+=['','## Prediction on the same first returns after sleep','',
            'Mean squared vector error on the long-sleep path. Lower is better.','',
            '| Body | Returns | Long | Short | Rest |','|---|---|---|---|---|']
    for i,name in enumerate(NAMES):
        losses=[r['arms']['long'][i]['first'] for r in rows]
        count=sum(x['n'] for x in losses)
        if count:
            scores=[sum(x[k] for x in losses)/count for k in ARMS]
            lines.append('| '+' | '.join([name,str(count),*[f'{x:.7f}' for x in scores]])+' |')
    return '\n'.join(lines)+'\n'


def publish_local(path,text):
    temp=path.with_suffix('.partial')
    temp.write_text(text,encoding='utf8')
    temp.replace(path)


def run(home,source,until,frames=320,limit=None):
    if home.resolve().is_relative_to(ROOT.resolve()) or frames<10:
        raise ValueError('Use private storage and at least ten ticks')
    home.mkdir(parents=True,exist_ok=True)
    summary=home/'morning.md'
    rows=[]
    def check():
        if datetime.now().astimezone()>=until or (home/'STOP').exists():
            raise InterruptedError
    config=founder(True)
    long_config=founder(long=True)
    base=json.loads(encode(long_config))
    base['board']['body']['ears']['night'].pop('long')
    if digest(base)!=digest(config):
        raise ValueError('Awake genomes differ')
    start=load(source,config,'dawn') if source else None
    meta=dict(source=digest(start),frames=frames,genome=digest(long_config))
    spec=home/'study.json'
    if spec.exists() and json.loads(spec.read_bytes())!=meta:
        raise ValueError('Use the original founders and study settings')
    if not spec.exists():
        spec.write_bytes(encode(meta))
    for file in sorted(home.glob('day-*.json')):
        n=len(rows)+1
        row=json.loads(file.read_bytes())
        if row['day']!=n:
            raise ValueError('Missing day')
        start=load(home/f'dawn-{n:06}.json',config,'dawn',n)
        if digest(start)!=row['dawn']:
            raise ValueError('Wrong continuation')
        rows.append(row)
    try:
        while limit is None or len(rows)<limit:
            check()
            n=len(rows)+1
            publish_local(summary,report(rows,f'Running day {n}. Ends by {until.isoformat()}.'))
            start,row=cycle(config,long_config,start,n,frames,check)
            path=home/f'dawn-{n:06}.json'
            if not path.exists():
                checkpoint(path,config,start,n,'dawn')
            if load(path,config,'dawn',n)!=start:
                raise ValueError('Dawn mismatch')
            row['dawn']=digest(start)
            publish_local(home/f'day-{n:06}.json',encode(row).decode())
            rows.append(row)
            print(datetime.now().isoformat(),n,flush=True)
    except InterruptedError:
        pass
    except Exception as exc:
        publish_local(summary,report(rows,'Interrupted by '+type(exc).__name__))
        raise
    publish_local(summary,report(rows,'Stopped at '+datetime.now().astimezone().isoformat()))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('home',type=Path)
    parser.add_argument('--source',type=Path)
    parser.add_argument('--until',type=datetime.fromisoformat,required=True)
    parser.add_argument('--frames',type=int,default=320)
    parser.add_argument('--days',type=int)
    args=parser.parse_args()
    if args.until.tzinfo is None:
        parser.error('Include UTC offset')
    run(args.home,args.source,args.until,args.frames,args.days)
