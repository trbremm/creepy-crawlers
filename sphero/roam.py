"""Supervised T1 exploration. The volume alone chooses motion."""
import argparse, json, math, subprocess, time
from contextlib import contextmanager
from threading import Thread
from queue import Empty, Queue
from pathlib import Path
from pandora.roam import verify, read_state, write_state, reconnect, load, ROOT
from pandora.curious import command
from pandora.senses import mask
from mendel import rings
from .whole_stream import select, stream, infrared, ODOMETRY
from .whole_ports import packet, lamps, pixel
from .power import inspect_power, watch_power
from .curious_t1 import PAIR_LIMIT as LIMIT, GAIN
from . import hardware as hw


@contextmanager
def brain(*,ear=False,core=None):
    cmd=(['node','--permission','--allow-fs-read=pandora/thump.mjs','--allow-fs-read=volumes',
          '--allow-fs-read=docs/bolt','--allow-fs-read=docs/frankenbolt','pandora/thump.mjs']
         if ear else command(rings=True))
    if core is not None:
        from pandora.seam_births import core_command
        cmd=core_command(core)
    proc=subprocess.Popen(cmd,cwd=ROOT,text=True,stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    replies=Queue()
    def read():
        for line in proc.stdout:
            replies.put(line)
    thread=Thread(target=read,daemon=True)
    thread.start()
    def call(msg,timeout=hw.COMMAND_TIMEOUT):
        hw.emit(proc.stdin,msg)
        result=json.loads(hw.take(replies,timeout))
        if not ear and result['attempts']!=0:raise RuntimeError('network')
        return result
    try:
        yield call
    finally:
        proc.kill()
        proc.wait()
        thread.join()
        proc.stdin.close()
        proc.stdout.close()


def history(folder,board):
    founder=load(folder/'board.json')
    last=read_state(folder/'origin.json',founder)
    extended=False
    for path in sorted(folder.glob('session-*/window-??.json')):
        extended=extended or 'rings' in load(path)['state']
        current=read_state(path,board if extended else founder)
        if current['parent']!=last['checksum']:raise ValueError('broken lineage')
        last=current
    return last


def encode(intent,angle,limit=LIMIT):
    if not math.isfinite(intent['speed']):raise ValueError('invalid speed')
    return hw.encode(intent,GAIN,0,angle,cap=limit)


def gate(t,v,baseline,gap,age,*,continuous=False):
    if not all(map(math.isfinite,(t,v,gap,age))):raise ValueError('bad telemetry')
    if not continuous and (not 0<gap<=.25 or age>.25):raise TimeoutError('stale telemetry')
    # Once running, measured speed is sensory feedback. Bound the command in encode().
    if t<.7 or (continuous and baseline<5):
        if v>.01:raise RuntimeError('not still')
        return 'baseline'
    if baseline<5:raise RuntimeError('short baseline')
    return 'open'


def explore(toy,frame,call,power,alerts,folder,board,parent,live=lambda *args:True,senses=None,observer=None,rotation=None,*,limit=LIMIT,report=None,link=None,continuous=False):
    clock=hw.SensorClock() if continuous else None
    travel=0.
    angle=applied=0
    last=-1
    feedback={}
    previous=None
    start=None
    # Keep historical trace naming, but use one uninterrupted brain per connection.
    base=folder/'window-01'
    baseline=still=0
    saved=None
    last_light=None
    def stop():
        toy.drive_control.roll_stop(angle)
    try:
        if not live():return
        ir=infrared(toy)
        ir_time=time.monotonic()
        with base.with_suffix('.jsonl').open('x') as out:
            hw.emit(out,dict(event='start',power=power,parent=parent['checksum'],continuous=True,
                             **({'clockwise':90} if rotation else {}),
                             genome=board.get('memory',{}).get('gene')))
            while live():
                try:
                    ts,raw,events=frame()
                except Empty:
                    if not continuous:raise
                    if not alerts.empty():raise RuntimeError('power changed')
                    continue
                if continuous:
                    if time.monotonic()-ts>=hw.SAMPLE_TIMEOUT:continue
                    sensor_t=clock.advance(ts)
                    if sensor_t is None:continue
                # Preserve unknown packets in the trace without inventing receptor values.
                sensed=[e for e in events if not (e['event']=='collision_detected'
                                                  and 'undecoded' in e['value'])]
                if start is None:
                    start=ts
                sample=packet(ts-start,raw,None,previous,power,
                              ir if abs(ts-ir_time)<.45 else None,sensed,feedback)
                gap=sample['t']-previous['t'] if previous else .1
                t=ts-start
                v=math.hypot(*sample['velocity'])
                if previous:travel+=gap*(v+math.hypot(*previous['velocity']))/2
                previous=sample
                off=senses(sample) if senses else ()
                perceived=mask(sample,off,last_light)
                if continuous:perceived=dict(perceived,t=sensor_t)
                if rotation:perceived=rotation(perceived)
                if board.get('cloud',{}).get('paired'):
                    perceived=dict(perceived,ports={k:v for k,v in perceived['ports'].items()
                                                   if k in ('velocity','acceleration','speed','applied_roll')})
                last_light=perceived['light']
                if link is not None:link.inputs('yin',perceived)
                # Native packets outside the eight-channel alphabet stay in the raw trace.
                if 'voice' in board and perceived['ports'].get('message',[0])[0] > 7:
                    perceived=dict(perceived,ports={k:v for k,v in perceived['ports'].items() if k!='message'})
                result=call(dict(samples=[perceived]))
                intent=result['rows'][0]
                if observer:observer(t,result['state'])
                now=time.monotonic()
                if not alerts.empty():raise RuntimeError('power changed')
                mode=gate(t,v,baseline,gap,now-ts,continuous=continuous)
                if 'thump' in intent and not intent['thump']['ready']:
                    mode='baseline'
                if not live(mode,travel):
                    stop()
                    mode='cancelled'
                elif continuous and now-ts>=hw.SAMPLE_TIMEOUT:
                    # Keep the actual feedback, never reissue an obsolete intent.
                    saved=result['state']
                    hw.emit(out,dict(event='late',sample=perceived,host_t=ts,age=now-ts,intent=intent))
                    continue
                baseline+=int(mode=='baseline')
                motor,heading,actual=encode(intent,angle,limit) if mode=='open' else (0,angle,hw.STOP)
                if rotation and motor:
                    heading=(heading+90)%360
                    actual=dict(actual,heading=math.radians(-heading)%math.tau)
                if motor and ((motor,heading)!=(applied,angle) or now-last>=hw.ROLL_REFRESH):
                    toy.drive_control.roll_start(heading,motor)
                    angle,last=heading,now
                elif not motor and applied:
                    stop()
                applied=motor
                if report:report('yin',t,v,motor,heading,mode,sample['velocity'])
                feedback['applied_roll']=[actual['speed']*f(actual['heading']) for f in (math.cos,math.sin)]
                still=still+1 if mode=='open' and not motor and v<.01 else 0
                if link is not None and mode!='cancelled':
                    intent['link']=link.outputs('yin',intent)
                if still==4 and 'applied_matrix' not in feedback and 'matrix' in intent['actions']:
                    if link is None:feedback.update(lamps(toy,intent['actions']))
                    feedback.update(pixel(toy,intent['actions']))
                hw.emit(out,dict(event='frame',host_t=ts,sample=perceived,off=sorted(off),raw=raw,events=events,intent=intent,travel_m=travel,
                                 mode=mode,motor=motor,angle=angle,send_t=now,still=still,feedback=feedback))
                saved=result['state']
                if mode=='cancelled':break
                if still>=2 and time.monotonic()-ir_time>.5:
                    ir=infrared(toy)
                    ir_time=time.monotonic()
    finally:
        stop()
        if saved is not None:
            write_state(base.with_suffix('.json'),board,saved,parent['checksum'])
        if 'applied_leds' in feedback:lamps(toy,dict(front=[0]*3,back=[0]*3))
        if 'applied_matrix' in feedback:pixel(toy,dict(matrix=feedback['applied_matrix'][:2]+[0]*3))


def run(p,live=lambda *args:True,senses=None,*,profile='rings',observer=None):
    from spherov2.utils import ToyUtil
    if profile=='rings':
        verify(p)
        board=rings.grow(rings.write())
        parent=history(p,board)
        folder=p/f"session-{1+len(list(p.glob('session-*'))):04}"
        core=None
        saved=reconnect(parent['state'])
    else:
        from pandora.bolt_catalogue import branch
        core,board,parent,folder=branch(profile)
        saved=parent['state']
    with brain(core=core) as call:
        call(dict(board=board,saved=saved),10)
        if not live():return
        with select() as toy:
            if not live():return
            toy.wake()
            power=inspect_power(toy)
            print(power,flush=True)
            if not power['allowed']:raise RuntimeError('power blocked')
            folder.mkdir()
            alerts=Queue()
            watch_power(toy,alerts)
            ToyUtil.set_locator_flags(toy,False)
            toy.drive_control.roll_stop(0)
            try:
                with stream(toy,ODOMETRY) as frame:
                    explore(toy,frame,call,power,alerts,folder,board,parent,live,senses,observer)
            finally:
                toy.drive_control.roll_stop(0)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('folder',type=Path)
    parser.add_argument('--arm',action='store_true',required=True)
    run(parser.parse_args().folder)

