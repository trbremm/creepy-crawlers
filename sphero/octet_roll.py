"""Single bounded physical trial for the saved octet-roll brain."""
import argparse
import json
import math
from pathlib import Path
from queue import Queue
import time
from mendel import octets
from volumes.octets import Chain
from pandora.octet_roll import SOURCE, digest
from .whole_stream import select, stream, ODOMETRY
from .power import inspect_power, watch_power
from .hardware import planar, emit, encode
from .curious_t1 import GAIN

CAP = 12
PEAK = .30
SUSTAINED = .22


def load():
    folder = SOURCE.parents[1]/"octet-roll-02"
    boards = octets.grow(json.loads(SOURCE.read_bytes()))
    if len(boards)!=32 or digest(boards)!=json.loads((folder/"results.json").read_bytes())["board_hash"]:
        raise ValueError("Unexpected brain")
    return boards


def think(chain,velocity,drive,steps=3):
    for _ in range(steps):
        tail = chain.step([v/drive for v in velocity])[-1]
    return dict(speed=math.hypot(*tail)*drive,heading=math.atan2(tail[1],tail[0]))


def check(ts,last,raw,events,alerts,*,explore=False,previous_speed=0.):
    velocity = planar(raw["velocity"])
    speed = math.hypot(*velocity)
    if not math.isfinite(speed) or speed>(PEAK if explore else .12):
        raise RuntimeError("Velocity limit")
    if explore and min(speed, previous_speed)>SUSTAINED:
        raise RuntimeError("Sustained velocity limit")
    if last is not None and not 0<ts-last<=.25:
        raise TimeoutError("Telemetry gap")
    if any(e["event"]=="gyro_max" or (not explore and e["event"]=="collision_detected") for e in events):
        raise RuntimeError("Impact or gyro limit")
    if not alerts.empty() or time.monotonic()-ts>.20:
        raise RuntimeError("Power or telemetry age")
    return velocity


def run(boards,path,*,explore=False,seconds=None,cancelled=lambda: False):
    from spherov2.utils import ToyUtil
    chain = Chain(boards)
    drive = boards[-1]["body"]["drive"]
    alerts = Queue()
    with path.open("x") as out,select() as toy:
        toy.wake()
        power = inspect_power(toy)
        steps = 1 if explore else 3
        duration = seconds if explore else 2.4
        emit(out,dict(event="power",power=power,board=digest(boards),cap=CAP,gain=GAIN,
                      explore=explore,steps=steps,duration=duration,
                      peak=PEAK if explore else .12,sustained=SUSTAINED if explore else None))
        if not power["allowed"]:
            raise RuntimeError("Power denied")
        watch_power(toy,alerts)
        ToyUtil.set_locator_flags(toy,False)
        angle = motor = 0
        start = last = None
        baseline = 0
        previous_speed = 0.
        def stop():
            toy.drive_control.roll_stop(angle)
            emit(out,dict(event="stop",ts=time.monotonic()))
        try:
            stop()
            with stream(toy,ODOMETRY) as frame:
                try:
                    if explore:
                        deadline = time.monotonic()+6
                        quiet = None
                        while not cancelled():
                            ts,raw,events = frame()
                            emit(out,dict(event="preflight",ts=ts,raw=raw,events=events))
                            velocity = check(ts,last,raw,events,alerts,explore=True,previous_speed=previous_speed)
                            previous_speed = math.hypot(*velocity)
                            last = ts
                            if math.hypot(*velocity)>.01 or events:
                                quiet = None
                            elif quiet is None:
                                quiet = ts
                            elif ts-quiet>=.7:
                                break
                            if ts>deadline:
                                raise RuntimeError("Stillness unavailable")
                    while not cancelled():
                        ts,raw,events = frame()
                        emit(out,dict(event="sample",ts=ts,raw=raw,events=events))
                        velocity = check(ts,last,raw,events,alerts,explore=explore,previous_speed=previous_speed)
                        previous_speed = math.hypot(*velocity)
                        if start is None:
                            start=ts
                        last=ts
                        if duration is not None and ts-start>=duration:
                            break
                        if ts-start<.7:
                            if math.hypot(*velocity)>.01:
                                raise RuntimeError("Not still")
                            baseline+=1
                        elif baseline<5:
                            raise RuntimeError("Short baseline")
                        intent = think(chain,velocity,drive,steps)
                        if not math.isfinite(intent["speed"]):
                            raise ValueError("Invalid intent")
                        allowed = dict(speed=min(CAP/GAIN,intent["speed"]) if ts-start>=.7 else 0.,
                                       heading=intent["heading"])
                        units,heading,actual = encode(allowed,GAIN,0,angle)
                        now = time.monotonic()
                        if cancelled() or (duration is not None and now-start>=duration):
                            break
                        if now-ts>.19 or not alerts.empty():
                            raise RuntimeError("Late command or power alert")
                        if units:
                            toy.drive_control.roll_start(heading,units)
                            angle=heading
                        elif motor:
                            stop()
                        motor=units
                        emit(out,dict(event="command",ts=ts,velocity=velocity,intent=intent,
                                      allowed=allowed,units=units,angle=heading,encoded=actual,
                                      send=now,returned=time.monotonic()))
                except Exception as exc:
                    stop()
                    emit(out,dict(event="fault",error=str(exc),kind=type(exc).__name__))
                    raise
                finally:
                    stop()
                stopped = time.monotonic()
                speeds=[]
                for _ in range(12):
                    ts,raw,events = frame()
                    v=planar(raw["velocity"])
                    emit(out,dict(event="settle",ts=ts,velocity=v,events=events))
                    if ts>stopped:
                        speeds.append(math.hypot(*v))
                if len(speeds)<4 or not all(v<.01 for v in speeds[-4:]):
                    raise RuntimeError("Stop unconfirmed")
                print("Final speeds",speeds[-4:])
                if explore:
                    with path.with_suffix(".state.json").open("x") as f:
                        json.dump(dict(board=digest(boards),state=chain.snapshot()),f,allow_nan=False)
        finally:
            stop()


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--arm",action="store_true",required=True)
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--explore",action="store_true")
    parser.add_argument("--seconds",type=int,choices=(10,30))
    args=parser.parse_args()
    if args.explore:
        import ctypes
        from threading import Event, Thread
        escape = ctypes.windll.user32.GetAsyncKeyState
        escape(27)
        halt = Event()
        def watch():
            while not halt.wait(.02):
                if escape(27) or args.out.with_suffix(".stop").exists():
                    halt.set()
        Thread(target=watch,daemon=True).start()
        try:
            run(load(),args.out,explore=True,seconds=args.seconds,cancelled=halt.is_set)
        finally:
            halt.set()
    else:
        run(load(),args.out)

