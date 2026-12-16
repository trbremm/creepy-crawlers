"""T1 body adapter. Motion and display are independently gated."""
import argparse,math,time,json
from pathlib import Path
from queue import Queue
from .whole_stream import select,stream,infrared
from .whole_ports import packet,lamps,pixel,wheels,transmit
from .curious_t1 import worker,GAIN,LIMIT
from . import hardware as hw
from .power import watch_power,inspect_power
from pandora.whole import verify,whole


def run(toy,step,out,mode='observe',display=False,ir_tx=False):
    from spherov2.utils import ToyUtil
    moving=mode!='observe'
    raw_mode=mode=='wheels'
    power=inspect_power(toy)
    hw.emit(out,dict(event='power',**power))
    if moving and not power['allowed']:raise RuntimeError('power blocked')
    alerts=Queue()
    watch_power(toy,alerts)
    angle=0
    applied=0
    previous=None
    last=-1
    feedback={}
    n=0
    at_rest=0
    shown=False
    def stop():
        if raw_mode:
            hw.send_pair(toy,dict(left=0,right=0))
        else:
            toy.drive_control.roll_stop(angle)
    try:
        if moving:
            ToyUtil.set_locator_flags(toy,False)
            ToyUtil.reset_locator(toy)
            if raw_mode:toy.set_stabilization(0)
            stop()
        with stream(toy) as frame:
            try:
                ir=infrared(toy)
                ir_time=time.monotonic()
                deadline=ir_time+4.9
                while time.monotonic()<deadline:
                    ts,raw,events=frame()
                    if not alerts.empty():raise RuntimeError('power changed')
                    if n==0:
                        start=ts
                        origin=hw.planar(raw['locator'])
                    t=ts-start
                    if t>=4.7:break
                    if time.monotonic()-ts>.25:raise TimeoutError('stale telemetry')
                    sample=packet(t,raw,origin,previous,power,ir if abs(ts-ir_time)<.45 else None,events,feedback)
                    previous=sample
                    requested=step(sample,n)
                    actions=requested['intent']['actions']
                    if not alerts.empty() or time.monotonic()-ts>.25:raise RuntimeError('stale or power changed')
                    if moving and any(e['event']=='collision_detected' for e in events):
                        stop()
                        hw.emit(out,dict(event='impact',events=events,requested=requested))
                        break
                    now=time.monotonic()
                    motor,heading,actual=hw.encode(requested,GAIN,0,angle)
                    if motor>LIMIT:raise ValueError('speed limit')
                    if now>=start+2.5 or not moving:
                        motor=0
                        actual=hw.STOP
                    if moving:
                        if raw_mode:
                            enabled=motor and requested['gate']=='open'
                            feedback.update(wheels(toy,actions if enabled else dict(actions,brake=[1])))
                        else:
                            if motor and ((motor,heading)!=(applied,angle) or now-last>=hw.ROLL_REFRESH):
                                toy.drive_control.roll_start(heading,motor)
                                angle,last=heading,now
                            elif not motor and applied:
                                stop()
                            feedback['applied_roll']=[actual['speed']*f(actual['heading']) for f in (math.cos,math.sin)]
                    applied=motor
                    at_rest=at_rest+1 if not motor and math.hypot(*sample['velocity'])<.01 else 0
                    if at_rest>=4 and t>3.1 and not shown:
                        shown=True
                        if display:
                            feedback.update(lamps(toy,actions))
                            feedback.update(pixel(toy,actions))
                        if ir_tx: feedback.update(transmit(toy,actions))
                    hw.emit(out,dict(event='frame',frame=n,sample=sample,raw=raw,events=events,
                        requested=requested,feedback=feedback,motor=motor,angle=angle,send_t=now,
                        elapsed=time.monotonic()-ts,still=at_rest))
                    n+=1
                    if not applied and t>2.65 and n%5==0:
                        ir=infrared(toy)
                        ir_time=time.monotonic()
            finally:
                if moving:
                    stop()
                    hw.emit(out,dict(event='stop',still=at_rest))
    finally:
        if moving:
            stop()
            if raw_mode:toy.set_stabilization(1)
        if display and shown:
            lamps(toy,dict(front=[0]*3,back=[0]*3))
            pixel(toy,dict(matrix=feedback.get('applied_matrix',[0,0])[:2]+[0]*3))


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('folder',type=Path)
    parser.add_argument('--out',required=True,type=Path)
    parser.add_argument('--arm',choices=['roll','wheels'],default='observe')
    parser.add_argument('--display',action='store_true')
    parser.add_argument('--ir-tx',action='store_true')
    args=parser.parse_args()
    receipt=verify(args.folder)
    board=whole.grow(json.loads((args.folder/'genome.json').read_bytes()))
    with worker(board) as step,args.out.open('x',encoding='utf-8') as out,select() as toy:
        hw.emit(out,dict(event='session',board=receipt['board'],mode=args.arm,display=args.display,ir=args.ir_tx))
        toy.wake()
        run(toy,step,out,args.arm,args.display,args.ir_tx)
        hw.emit(out,dict(event='finished'))


if __name__=='__main__':main()

