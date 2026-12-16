"""Timed BOLT adapter. Default mode replays passive acceleration with drive off."""
import argparse, ctypes, json, math, subprocess, time
from itertools import count
from contextlib import contextmanager
from queue import Queue
from threading import Thread
import torch
from pandora.tree_t1 import ForecastTree, ROOT, tree_t1
from sphero.hardware import emit, take, encode, planar
from sphero.octet_roll import CAP, GAIN, check, select, stream, ODOMETRY, inspect_power, watch_power

P=ROOT/'frankenbolt-tree'


def acceleration(raw):
    # Provisional gravity correction and device axes from sphero.knock.translate.
    a=raw['accelerometer']
    p,r,yaw=[math.radians(raw['attitude'][k]) for k in ('pitch','roll','yaw')]
    left=math.sin(r)*a['z']-math.cos(r)*a['x']
    up=math.sin(r)*a['x']+math.cos(r)*a['z']
    f=math.cos(p)*a['y']+math.sin(p)*up
    return [9.80665*(math.cos(yaw)*f+math.sin(yaw)*left),
            9.80665*(math.cos(yaw)*left-math.sin(yaw)*f)]


@contextmanager
def worker():
    files=['pandora/tree_bolt.mjs','volumes/extrapolator.mjs','volumes/inertial_lobes.mjs','volumes/lobes.mjs']
    proc=subprocess.Popen(['node','--permission',*['--allow-fs-read='+f for f in files],files[0]],
                          cwd=ROOT,stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    replies=Queue()
    def read():
        for line in proc.stdout:
            replies.put(line)
    Thread(target=read,daemon=True).start()
    def call(timeout=.17,**msg):
        emit(proc.stdin,msg)
        result=json.loads(take(replies,timeout))
        if result['attempts']:raise RuntimeError('Network attempt')
        return result
    try:
        yield call
    finally:
        proc.kill()
        proc.wait()


class Loop:
    def __init__(self,call,board):
        call(3,board=board)
        self.call=call
        self.tree=ForecastTree(board['tree'],True)
        self.period=board['tree']['period']
        self.signal=self.last=None
        self.i=0

    def sense(self,t,raw):
        dt=t-self.last if self.last is not None else .1
        self.last=t
        inputs=dict(dt=dt,acceleration=acceleration(raw),signal=self.signal)
        return inputs|self.call(**inputs)

    def commit(self,delivered,warm=False):
        result=self.call(2 if warm else .18,delivered=delivered,project=self.i%self.period==0)
        self.signal=None
        if 'future' in result:
            result['tree']=self.tree.step(result['future'])
            self.signal=result['tree']['signal']
        self.i+=1
        return result


def passive(call,board):
    frames=[json.loads(line) for line in (P/'passive.jsonl').read_text().splitlines()][2:]
    loop=Loop(call,board)
    for i,row in enumerate(frames):
        t=row['host_t']
        raw=row['raw']
        if math.hypot(*planar(raw['velocity']))>.01 or row['events']:raise RuntimeError('Passive motion')
        start=time.monotonic()
        result=loop.sense(t,raw)
        if i==len(frames)-1:loop.i=loop.period
        reply=loop.commit([0,0],True)
        print(i,round(result['dt'],3),round(math.hypot(*result['request'])*GAIN,3),
              round(time.monotonic()-start,3),reply.get('tree',''),flush=True)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--arm',action='store_true')
    parser.add_argument('--shoebox',action='store_true')
    parser.add_argument('--log-contacts',action='store_true')
    parser.add_argument('--low-drive',action='store_true')
    args=parser.parse_args()
    if args.low_drive and not args.log_contacts:parser.error('Requires --log-contacts')
    if args.log_contacts and not args.shoebox:parser.error('Requires --shoebox')
    torch.set_num_threads(1)
    card=json.loads((P/'genome.json').read_bytes())
    board=tree_t1.grow(card)
    if board!=json.loads((P/'board.json').read_bytes()):raise ValueError('Board mismatch')
    with worker() as call:
        passive(call,board)
        if args.arm:trial(Loop(call,board),args.shoebox,args.log_contacts,args.low_drive)


def trial(loop,shoebox=False,log_contacts=False,low_drive=False):
    from spherov2.utils import ToyUtil
    alerts=Queue()
    path=P/('preference.jsonl' if shoebox else 'physical.jsonl')
    if log_contacts:path=P/'contacts.jsonl'
    if low_drive:path=P/'low-drive.jsonl'
    cap=3 if low_drive else CAP
    peak=.22 if low_drive else (.20 if shoebox else .12)
    duration=None if shoebox else 10
    previous=0.
    escape=ctypes.windll.user32.GetAsyncKeyState
    escape(27)
    def cancel():
        if escape(27) or path.with_suffix('.stop').exists():raise RuntimeError('Cancelled')
    with select() as toy,path.open('x') as out:
        toy.wake()
        power=inspect_power(toy)
        emit(out,dict(power=power,cap=cap,gain=GAIN,seconds=duration,peak=peak,
                      sustained=.16 if shoebox else None,log_contacts=log_contacts))
        if not power['allowed']:raise RuntimeError('Power denied')
        watch_power(toy,alerts)
        ToyUtil.set_locator_flags(toy,False)
        angle=motor=0
        def stop():
            toy.drive_control.roll_stop(angle)
            emit(out,dict(stop=time.monotonic()))
        try:
            stop()
            with stream(toy,ODOMETRY) as frame:
                last=start=None
                try:
                    if shoebox:
                        quiet=0
                        for _ in range(75):
                            cancel()
                            ts,raw,events=frame()
                            emit(out,dict(preflight=ts,raw_start=raw,events=events))
                            velocity=check(ts,last,raw,events,alerts)
                            last=ts
                            quiet=quiet+1 if math.hypot(*velocity)<.01 and not events else 0
                            if quiet>=10:break
                        else:raise RuntimeError('No quiet startup')
                    for i in count():
                        cancel()
                        ts,raw,events=frame()
                        emit(out,dict(i=i,ts=ts,raw=raw,events=events))
                        velocity=check(ts,last,raw,events,alerts,explore=shoebox)
                        measured=math.hypot(*velocity)
                        if shoebox:
                            if measured>peak or min(previous,measured)>.16:
                                raise RuntimeError('Shoebox speed limit')
                            if not log_contacts and any(e['event']=='collision_detected' for e in events):
                                raise RuntimeError('Collision notification')
                            previous=measured
                        last=ts
                        if i<26 and (math.hypot(*velocity)>.01 or events):
                            raise RuntimeError('Unsettled baseline')
                        if i==26:start=ts
                        if duration and start is not None and time.monotonic()-start>=duration:break
                        decision=loop.sense(ts,raw)
                        x,y=decision['request']
                        speed=math.hypot(x,y)
                        if not math.isfinite(speed):raise RuntimeError('Invalid request')
                        allowed=dict(speed=min(cap/GAIN,speed) if start is not None else 0.,
                                     heading=math.atan2(y,x))
                        units,heading,actual=encode(allowed,GAIN,0,angle)
                        cancel()
                        now=time.monotonic()
                        if now-ts>.19 or not alerts.empty():raise RuntimeError('Late command or power alert')
                        if duration and start is not None and now-start>=duration:break
                        if units:
                            toy.drive_control.roll_start(heading,units)
                            angle=heading
                        elif motor:stop()
                        motor=units
                        returned=time.monotonic()
                        delivered=[actual['speed']*f(actual['heading']) for f in (math.cos,math.sin)]
                        emit(out,dict(i=i,decision=decision,units=units,heading=heading,delivered=delivered,
                                      send=now,returned=returned))
                        if returned-ts>.19:raise RuntimeError('Slow Bluetooth')
                        reply=loop.commit(delivered,warm=start is None)
                        emit(out,dict(i=i,reply=reply,completed=time.monotonic()))
                except Exception as exc:
                    emit(out,dict(fault=repr(exc)))
                    raise
                finally:
                    stop()
                    stopped=time.monotonic()
                    speeds=[]
                    for _ in range(50 if shoebox else 12):
                        ts,raw,events=frame()
                        v=math.hypot(*planar(raw['velocity']))
                        emit(out,dict(settle=v,ts=ts,events=events))
                        if ts>stopped:speeds.append(v)
                        if len(speeds)>=12 and all(v<.01 for v in speeds[-4:]):break
                    if len(speeds)<4 or not all(v<.01 for v in speeds[-4:]):
                        raise RuntimeError('Stop unconfirmed')
                    print('Final speeds',speeds[-4:])
        finally:stop()


if __name__=='__main__':main()
