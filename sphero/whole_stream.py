"""T1 telemetry primitive. A stand-alone capture never calls a motor or IR transmitter."""
from contextlib import contextmanager
import json, math, sys, time
from pathlib import Path
from queue import Queue,Empty
from .power import inspect_power,check_sample
from .hardware import observation,STOP,planar,emit
from .curious_t1 import ADDRESS

GROUPS=('quaternion','attitude','accelerometer','accel_one','locator','velocity','gyroscope','ambient_light')
EVENTS=('collision_detected','gyro_max','magnetometer_north_yaw','robot_to_robot_infrared_message_received')
INERTIAL=('accelerometer','gyroscope')
ODOMETRY=tuple(k for k in GROUPS if k!='locator')


def select():
    from spherov2 import scanner
    from spherov2.toy.bolt import BOLT
    targets=[t for t in scanner.find_toys(toy_types=(BOLT,),timeout=9)
             if t.address.upper()==ADDRESS and t.name=='SB-978B']
    if len(targets)!=1:
        raise RuntimeError('T1 unavailable')
    return targets[0]


def infrared(toy):
    from .prism_ir import read, receptors, ORDER
    ports=receptors(read(toy))
    result=dict(zip(ORDER, ports["ir"]))
    if "message" in ports:result["message"]=ports["message"][0]
    return result


def guarded_collision(descriptor):
    key,decode=descriptor
    def receive(listener,packet):
        if len(packet.data)!=18:
            listener(dict(undecoded=bytes(packet.data).hex()))
            return
        decode(listener,packet)
    return key,receive


@contextmanager
def stream(toy,groups=GROUPS,*,latest=False):
    from spherov2.commands.sensor import CollisionDetectionMethods as C, Sensor
    q=Queue()
    events=Queue()
    def event(name):
        def receive(value):
            if hasattr(value,'_asdict'):value=value._asdict()
            events.put((time.monotonic(),name,value))
        return receive
    hooks={name:event(name) for name in EVENTS}
    fields=[(g,k,v) for schema in [toy.sensors,toy.extended_sensors]
            for g,d in schema.items() if g in groups for k,v in d.items()]
    def receive(values):
        q.put((time.monotonic(),values))
    def frame():
        ts,values=q.get(timeout=.1 if latest else .4)
        if latest:
            # Drop queued sensor snapshots, keeping discrete notifications below.
            while True:
                try:
                    newer=q.get_nowait()
                except Empty:
                    break
                if newer[0]>ts:
                    ts,values=newer
        if len(values)!=len(fields):
            raise ValueError(f'packet has {len(values)} fields, expected {len(fields)}')
        raw={}
        for (g,k,v),x in zip(fields,values):
            x=v.modifier(x) if v.modifier else x
            if not math.isfinite(x):raise ValueError(g)
            raw.setdefault(g,{})[k]=x
        if groups==ODOMETRY:
            for key in ('x','y'):
                if not math.isfinite(raw['velocity'][key]):raise ValueError('velocity')
        elif groups!=INERTIAL:check_sample(raw)
        alerts=[]
        while not events.empty():
            t,name,value=events.get()
            alerts.append(dict(event=name,value=value,host_t=t))
        return ts,raw,alerts
    def mask(schema):
        return sum(v.bit for g,d in schema.items() if g in groups for v in d.values())
    try:
        for name,hook in hooks.items():
            if name=='collision_detected':
                toy._add_listener(guarded_collision(Sensor.collision_detected_notify),hook)
            else:getattr(toy,'add_'+name+'_notify_listener')(hook)
        toy.enable_gyro_max_notify(True)
        toy.configure_collision_detection(C.ACCELEROMETER_BASED_DETECTION,70,70,30,30,10)
        toy.set_sensor_streaming_mask(0,0,0)
        toy.add_sensor_streaming_data_notify_listener(receive)
        toy.set_extended_sensor_streaming_mask(mask(toy.extended_sensors))
        toy.set_sensor_streaming_mask(100,0,mask(toy.sensors))
        yield frame
    finally:
        toy.set_sensor_streaming_mask(0,0,0)
        toy.set_extended_sensor_streaming_mask(0)
        toy.enable_gyro_max_notify(False)
        toy.configure_collision_detection(C.NO_COLLISION_DETECTION,0,0,0,0,0)


def capture(path,reset=False,inertial=False,odometry=False):
    with path.open('x',encoding='utf-8') as out,select() as toy:
        toy.wake()
        if reset:
            from spherov2.utils import ToyUtil
            ToyUtil.reset_locator(toy)
        emit(out,dict(power=inspect_power(toy)))
        try:
            ir=infrared(toy)
            emit(out,dict(ir=ir))
        except Exception as exc:
            emit(out,dict(ir=None,error=str(exc)))
        with stream(toy,INERTIAL if inertial else ODOMETRY if odometry else GROUPS) as frame:
            for i in range(24):
                t,raw,alerts=frame()
                emit(out,dict(host_t=t,raw=raw,events=alerts))


if __name__=='__main__':
    capture(Path(sys.argv[1]),'--reset-locator' in sys.argv[2:],'--inertial' in sys.argv[2:],'--odometry' in sys.argv[2:])

