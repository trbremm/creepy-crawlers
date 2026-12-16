"""Whole T1 replay and independent port interventions."""
from .curious import ROOT,worker,save,digest,Path,json
from mendel import whole
from sphero.whole_ports import packet
from sphero.hardware import planar
from copy import deepcopy

OP='pandora/whole.py'
GOAL='Have all sensors and actions connected to the brain'
TRACE=ROOT/'sphero/results/t1-whole-still-01.jsonl'


def samples():
    power,ir,*rows=[json.loads(line) for line in TRACE.read_text().splitlines()]
    result=[]
    origin=planar(rows[0]['raw']['locator'])
    for r in rows:
        result.append(packet(r['host_t']-rows[0]['host_t'],r['raw'],origin,
            result[-1] if result else None,power['power'],ir['ir'],r['events'],{}))
    return result


def audit(board):
    rows=samples()
    seed=deepcopy(rows[0])
    seed['ports']={name:[0]*len(scale) for name,scale in whole.INPUTS.items()}
    keys=[];tests=[]
    def case(x):
        return dict(board=board,samples=[seed,dict(x,t=.1)])
    tests.append(case(seed))
    for name,scales in whole.INPUTS.items():
        for i,v in enumerate(scales):
            x=deepcopy(seed)
            x['ports'][name][i]=v
            if name=='velocity':x['velocity'][i]=v
            tests.append(case(x))
            keys.append(f'{name}.{i}')
    tests.append(case(dict(seed,light=seed['light']*2)))
    keys.append('light')
    results=worker(tests)
    reference=results[0]
    changes={}
    for key,test in zip(keys,results[1:]):
        assert reference['state']['bend']!=test['state']['bend'],key
        a,b=[r['rows'][-1]['actions'] for r in [reference,test]]
        changes[key]=[k for k in a if a[k]!=b[k]]
        assert changes[key],key
    live=worker([dict(board=board,samples=rows)])[0]
    mid=worker([dict(board=board,samples=rows[:12])])[0]
    tail=worker([dict(board=board,saved=mid['state'],samples=rows[12:])])[0]
    assert mid['rows']+tail['rows']==live['rows'] and tail['state']==live['state']
    for row in live['rows']:
        assert {k:len(v) for k,v in row['actions'].items()}==whole.OUTPUTS
    return dict(inputs=changes,outputs=whole.OUTPUTS,live_channels=list(rows[1]['ports'])+['light'],
                resumed=True,recorded=live)


def grow(request,folder):
    if request!=GOAL:raise ValueError(GOAL)
    p=Path(folder)
    p.mkdir(exist_ok=False,parents=True)
    card=whole.write()
    board=whole.grow(card)
    save(p/'request.json',dict(operation=OP,request=request,steering='Integrate them!',body='T1'))
    save(p/'genome.json',card)
    save(p/'board.json',board)
    save(p/'audit.json',audit(board))
    return verify(p)


def verify(folder):
    p=Path(folder)
    read=lambda file:json.loads((p/file).read_bytes())
    board=whole.grow(read('genome.json'))
    assert board==read('board.json') and read('request.json')['request']==GOAL
    report=audit(board)
    assert report==read('audit.json')
    return dict(inputs=len(report['inputs']),outputs=report['outputs'],board=digest(board),restart=True)


def physical_review(folder,trace):
    """Interventions hold the actual sensory history and previous actions fixed."""
    import math
    from sphero.curious_t1 import Gate,GAIN
    from sphero.hardware import encode
    p=Path(folder)
    board=whole.grow(json.loads((p/'genome.json').read_bytes()))
    log=[json.loads(line) for line in Path(trace).read_text().splitlines()]
    assert log[0]['board']==digest(board) and log[-1]['event']=='finished'
    frames=[r for r in log if r['event']=='frame']
    rows=[r['sample'] for r in frames]
    tests={'live':rows}
    for k in sorted(set().union(*(s['ports'] for s in rows))):
        alt=deepcopy(rows)
        for s in alt:
            s['ports'].pop(k,None)
            if k=='velocity':s['velocity']=[0,0]
        tests[k]=alt
    tests['light']=[dict(s,light=rows[0]['light']) for s in rows]
    results=worker([dict(board=board,samples=v) for v in tests.values()])
    live=results[0]['rows']
    assert live==[r['requested']['intent'] for r in frames]
    active=[r for r in frames if r['motor']]
    changes={}
    for name,res in zip(tests,results):
        gate=Gate()
        altered=0
        for frame,intent in zip(frames,res['rows']):
            req=gate.apply(frame['sample'],frame['frame'],intent)
            motor,angle,_=encode(req,GAIN,0,0)
            if frame['motor'] and (motor,angle)!=(frame['motor'],frame['angle']):
                altered+=1
        changes[name]=altered
    assert changes['live']==0
    end=frames[active[-1]['frame']+1] if active else None
    return dict(frames=len(rows),active=len(active),reproduced=len(live),power=log[1],
        seconds=end['send_t']-active[0]['send_t'] if end else 0,
        peak_mm=max(math.hypot(*s['position']) for s in rows)*1000,
        still=log[-2]['still'],display=frames[-1]['feedback'],
        light_range=[min(s['light'] for s in rows),max(s['light'] for s in rows)],
        changes=changes,events=[e for r in frames for e in r['events']])

