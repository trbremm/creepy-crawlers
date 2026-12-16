"""One supervised Yin run per server. No browser-supplied motor parameters."""
import math
import secrets
import threading
import time
import traceback
from .workbench import ROOT, _bluetooth
from .senses import GROUPS
from .bolt_catalogue import BRAINS,PLANAR,Scope


class Gesture:
    """Remember the quiet baseline even if a notification arrives after motion."""
    def __init__(self):
        self.quiet=0
        self.ready=False
        self.detected=None
        self.previous=None

    def update(self,raw,events,heard=False,calibrated=True):
        from sphero.hardware import planar
        speed=math.hypot(*planar(raw['velocity']))
        gyro=math.hypot(*raw['gyroscope'].values())
        accel=tuple(raw['accelerometer'][k] for k in 'xyz')
        delta=math.dist(accel,self.previous or accel)
        self.previous=accel
        hit=any(e['event']=='collision_detected' for e in events)
        quiet=speed<.01 and gyro<4 and delta<.06 and not hit and not heard
        self.quiet=self.quiet+1 if quiet else 0
        if self.ready and not self.detected:
            if heard:self.detected='Volume ear · thump'
            elif hit:self.detected='Tap'
            elif delta>.09 or gyro>9 or speed>.014:self.detected='Motion'
        if self.quiet>=6 and calibrated:self.ready=True
        if self.detected:return 'done' if self.quiet>=8 else 'detected'
        return 'tap' if self.ready else 'settling'


def tap_check(live):
    from sphero.whole_stream import select, stream, ODOMETRY
    from sphero.power import inspect_power
    from sphero.roam import brain
    with brain(ear=True) as listen,select() as toy:
        listen(None,5)
        if not live():return False
        toy.wake()
        if not inspect_power(toy)['allowed']:raise RuntimeError('Check battery and take Yin off charge')
        with stream(toy,ODOMETRY) as frame:
            deadline=time.monotonic()+30
            gesture=Gesture()
            start=None
            previous=None
            while live() and time.monotonic()<deadline:
                ts,raw,events=frame()
                if start is None:start=ts
                if time.monotonic()-ts>.25 or (previous is not None and not 0<ts-previous<=.25):
                    raise TimeoutError()
                previous=ts
                result=listen(dict(t=ts-start,**raw['accelerometer']))
                mode=gesture.update(raw,events,result['hit'],ts-start>=1)
                if mode=='done':return gesture.detected
                live(0,mode,0)
            if gesture.detected:raise RuntimeError('Motion detected · let Yin settle and retry')
    return False


class Remote:
    def __init__(self):
        self.lease=None
        from .pair_control import Pair
        self.pair=Pair()
        self.lock=threading.RLock()
        self.active=self.cancel=False
        self.ticket=secrets.token_hex(16)
        self.status='Ready'
        self.cm=0
        self.off=set()
        self.seen=set()
        self.brain='rings'
        self.scope=Scope()

    def observe(self,t,state):
        sides=[state['left'],state['right']] if 'left' in state else [state]
        peak=max((abs(x) for s in sides for ring in s.get('rings',[]) for bank in ring for x in bank),default=0)
        with self.lock:
            self.scope.meter('rings',peak,1,'',t)

    def senses(self,sample):
        with self.lock:
            self.scope.observe(sample)
            self.seen.update(key for key,(_,ports) in GROUPS.items()
                             if key in ('light','rings') or any(p in sample['ports'] for p in ports))
            return frozenset(self.off)

    def snapshot(self):
        with self.lock:
            return dict(active=self.active,status=self.status,
                        brains=BRAINS,brain=self.brain,scope=self.scope.snapshot(),
                        planar=sorted(PLANAR),
                        labels={k:g[0] for k,g in GROUPS.items()},off=sorted(self.off),seen=sorted(self.seen),
                        cm=self.cm,ticket=self.ticket)

    def request(self,data):
        if not isinstance(data,dict):raise ValueError()
        op=data.get('op')
        with self.lock:
            if op=='sense':
                key=data.get('key')
                if key=='reset':
                    self.off.clear()
                elif key=='all':
                    self.off.update(GROUPS)
                elif isinstance(key,str) and key in GROUPS and type(data.get('on')) is bool:
                    (self.off.discard if data['on'] else self.off.add)(key)
                else:raise ValueError()
                return self.snapshot()
            if op=='stop':
                self.ticket=secrets.token_hex(16)
                if self.active:
                    self.cancel=True
                    self.status='Stopping…'
                return self.snapshot()
            if op=='pulse':
                if self.active and data.get('lease')==self.lease and self.live():
                    self.until=time.monotonic()+1.6
                return self.snapshot()
            if op!='start' or data.get('ticket')!=self.ticket or self.active:
                raise ValueError()
            key=data.get('brain','rings')
            if not isinstance(key,str) or key not in BRAINS:raise ValueError()
            if not _bluetooth.acquire(False):raise RuntimeError()
            self.brain=key
            self.scope=Scope()
            self.active=True
            self.seen.clear()
            self.cancel=False
            self.cm=0
            self.until=time.monotonic()+1.6
            self.ticket=secrets.token_hex(16)
            self.lease=secrets.token_hex(16)
            self.status='Connecting to Yin…'
            threading.Thread(target=self.worker,daemon=False).start()
            return dict(self.snapshot(),lease=self.lease)

    def live(self,mode=None,travel=None):
        with self.lock:
            if time.monotonic()>=self.until:
                self.cancel=True
                self.status='Phone disconnected · stopping'
            if self.cancel:return False
            if mode:
                self.status='Brain on' if mode=='open' else 'Connecting to Yin…'
                self.cm=round(travel*100)
            return True

    def worker(self):
        try:
            from sphero import roam
            roam.run(ROOT/'frankenbolt-roam',self.live,self.senses,profile=self.brain,observer=self.observe)
            with self.lock:
                self.status='Stopped' if self.cancel else 'Finished · memory saved'
        except Exception as exc:
            traceback.print_exc()
            with self.lock:
                reason=str(exc) if isinstance(exc,(ValueError,RuntimeError)) else ''
                self.status='Interrupted · check Yin' + (' · '+reason[:65] if reason else '')
        finally:
            with self.lock:
                self.active=False
                self.ticket=secrets.token_hex(16)
                _bluetooth.release()

