"""One bounded T1 encounter. No motion without explicit arming."""
from argparse import ArgumentParser, Namespace
from contextlib import contextmanager
import math
import json
from queue import Queue
from threading import Thread
import subprocess
from pathlib import Path
from . import hardware as hw
from .light import reading
from pandora.curious import command, ROOT, verify, curious, worker as replay, digest

ADDRESS='CA:F2:AA:58:97:8B'
GAIN=936
LIMIT=20
PAIR_LIMIT=10


class Gate:
    motor_limit=LIMIT
    gap_limit=.25
    speed_limit=.22
    distance_limit=.20
    deadline=2.5

    def __init__(self):
        self.last=None
        self.still=0
        self.halt=None
        self.start=None

    def apply(self,sample,frame,intent):
        t=sample['t']
        v=math.hypot(*sample['velocity'])
        d=math.hypot(*sample['position'])
        speed,angle=intent['speed'],intent['heading']
        if not all(map(math.isfinite,(t,v,d,speed,angle))):
            raise ValueError('invalid motion')
        if self.last is not None and not 0<t-self.last<=self.gap_limit:
            self.halt=self.halt or 'timing'
        self.last=t
        if (self.speed_limit is not None and v>self.speed_limit) or d>=self.distance_limit:
            self.halt=self.halt or 'motion limit'
        settling=t<.7 or (self.gap_limit==math.inf and self.still<5)
        if settling:
            if v>.01:
                self.halt=self.halt or 'not still'
            self.still+=1
        elif self.still<5:
            self.halt=self.halt or 'short baseline'
        if t>=self.deadline:
            self.halt=self.halt or 'window closed'
        allowed=0 if self.halt or settling else min(self.motor_limit/GAIN,max(0,speed))
        return dict(speed=allowed,heading=angle,intent=intent,gate=self.halt or ('baseline' if settling else 'open'))


@contextmanager
def worker(board):
    process=subprocess.Popen(command(),cwd=ROOT,text=True,stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    replies=Queue()
    def read():
        for line in process.stdout:
            replies.put(line)
    thread=Thread(target=read,daemon=True)
    thread.start()
    def call(msg,seconds):
        hw.emit(process.stdin,msg)
        return json.loads(hw.take(replies,seconds))
    try:
        assert call(dict(board=board),10)=={'attempts':0}
        gate=Gate()
        def step(sample,frame):
            return gate.apply(sample,frame,call(dict(sample=sample),hw.COMMAND_TIMEOUT))
        yield step
        assert call({},2)=={'attempts':0}
    finally:
        process.stdin.close()
        if process.poll() is None:
            process.kill()
        process.wait()
        thread.join()
        process.stdout.close()


@contextmanager
def sensors():
    # Keep the older BOLT and T1 hardware host and their pinned masks unchanged.
    old,groups=hw.observation,hw.SENSORS
    def observe(t,raw,origin,previous,command):
        light=reading(raw)
        if light is None:
            raise ValueError('missing ambient light')
        return dict(old(t,raw,origin,previous,command),light=light)
    try:
        hw.SENSORS=(*groups,'ambient_light')
        hw.observation=observe
        yield
    finally:
        hw.SENSORS=groups
        hw.observation=old


def check(board):
    with worker(board) as step:
        result=[]
        for i in range(43):
            sample=dict(t=i/10,light=40+i,velocity=[0,0],position=[0,0])
            requested=step(sample,i)
            result.append(hw.encode(requested,GAIN,0,0)[0])
        assert all(m==0 for m in result[:7]+result[25:])
        assert 0<max(result)<=LIMIT
    for field,value in [('velocity',[.25,0]),('position',[.2,0]),('t',1.3)]:
        gate=Gate()
        for i in range(12):
            s=dict(t=i/10,light=20,velocity=[0,0],position=[0,0])
            if i==8:s[field]=value
            r=gate.apply(s,i,dict(speed=.2,heading=0))
            if i>=8:assert r['speed']==0
    with sensors():
        try:
            hw.observation(0,{},[0,0],None,hw.STOP)
        except ValueError:
            pass
        else:raise AssertionError('missing light accepted')


def review(folder,path):
    rows=[json.loads(line) for line in path.read_text().splitlines()]
    samples=[r['sample'] for r in rows if r['event']=='sample']
    commands=[r for r in rows if r['event']=='command']
    board=curious.grow(json.loads((folder/'genome.json').read_bytes()))
    assert digest(board)==rows[0]['board']
    active=[r for r in commands if r['motor']]
    rest=[math.hypot(*s['velocity']) for s in samples[-4:]]
    out=dict(samples=len(samples),active=len(active),stop=any(r['event']=='stop' for r in rows),
             finished=rows[-1]['event']=='finished',still=len(rest)==4 and max(rest)<.01)
    if samples:
        light=[s['light'] for s in samples]
        out.update(light=[min(light),max(light)],peak_mm=1000*max(math.hypot(*s['position']) for s in samples),
                   end_mm=1000*math.hypot(*samples[-1]['position']),final_speeds_mm_s=[v*1000 for v in rest])
        live,eye,memory=replay([dict(board=board,samples=samples,cut=c) for c in ({},{'eye':True},{'memory':True})])
        for r in commands:
            assert live['rows'][r['frame']]==r['requested']['intent']
        out['matched_replay']=len(commands)
        out['would_change_motor_or_heading']={}
        for k,trial in [('eye_removed',eye),('memory_removed',memory)]:
            changed=0
            for r in active:
                cmd=trial['rows'][r['frame']].copy()
                cmd['speed']=min(cmd['speed'],LIMIT/GAIN)
                m,a,_=hw.encode(cmd,GAIN,0,0)
                changed+=int((m,a)!=(r['motor'],r['heading_degrees']))
            out['would_change_motor_or_heading'][k]=changed
    if active:
        out['first_last_heading']=[active[i]['heading_degrees'] for i in [0,-1]]
        out['maximum_units']=max(r['motor'] for r in active)
        stops=[r for r in commands if r['frame']>active[-1]['frame'] and r['sent']]
        if stops:out['powered_s']=stops[0]['send_t']-active[0]['send_t']
    print(json.dumps(out,indent=2))
    return out


def main():
    parser=ArgumentParser()
    parser.add_argument('folder',type=Path)
    parser.add_argument('--arm',action='store_true')
    parser.add_argument('--out',type=Path)
    args=parser.parse_args()
    receipt=verify(args.folder)
    board=curious.grow(json.loads((args.folder/'genome.json').read_bytes()))
    check(board)
    if not args.arm:
        print('T1 dry checks passed')
        return
    if not args.out or args.out.exists():
        parser.error('fresh trace required')
    from spherov2 import scanner
    from spherov2.toy.bolt import BOLT
    targets=[t for t in scanner.find_toys(toy_types=(BOLT,),timeout=9)
             if t.address.upper()==ADDRESS and t.name=='SB-978B']
    if len(targets)!=1:
        raise RuntimeError('T1 unavailable')
    toy=targets[0]
    bounds=Namespace(mode='controller',seconds=4.8,gain=GAIN,heading_zero=0.)
    with worker(board) as step,sensors(),args.out.open('x',encoding='utf-8') as trace:
        hw.emit(trace,dict(event='session',format=1,mode='controller',name=toy.name,address=toy.address,
            model=toy.toy_type.display_name,sensors=hw.SENSORS,period_ms=hw.PERIOD_MS,
            gain=GAIN,heading_zero=0,motor_limit=LIMIT,controller='pandora/curious.mjs',board=receipt['board']))
        try:
            hw.run_body(hw.connected(toy),bounds,trace,step)
        except BaseException as exc:
            hw.emit(trace,dict(event='failure',error=type(exc).__name__))
            raise
        hw.emit(trace,dict(event='finished'))
    print('Host returned. Check the trace for motion and rest.')


if __name__=='__main__':
    main()

