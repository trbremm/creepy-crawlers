"""Paired offline Compass study. No Bluetooth imports beyond the pure host encoder."""
import json
import math
import random
import copy
import subprocess
from contextlib import contextmanager
from mendel import hemispheres
from .cord_life import ROOT,encode,NAMES
from .compass import Arena,practice
from sphero.hardware import encode as motor


def grow():
    board=hemispheres.grow(hemispheres.symphony())
    return dict(board=board,practice=[practice(board['body'],k) for k in NAMES])


@contextmanager
def worker(config,module="pandora/symphony.mjs"):
    with subprocess.Popen(['node',module],cwd=ROOT,
                          stdin=subprocess.PIPE,stdout=subprocess.PIPE) as p:
        def call(**kw):
            p.stdin.write(encode(kw)+b'\n')
            p.stdin.flush()
            line=p.stdout.readline()
            if not line:
                raise RuntimeError('Symphony worker stopped')
            return json.loads(line)
        try:
            call(config=config,reset=True)
            yield call
        finally:
            p.stdin.close()


class Floor(Arena):
    """Continuous rolling stress model alongside the measured short-pulse Arena.

    Follow delayed applied effort along the rate-limited body axis. Translational
    inertia, wall restitution and drag are approximations, not measured constants.
    """
    def __init__(self,body,seed):
        super().__init__(body,seed,extent=(.57,.43))
        self.traction=1.
        self.kick=(0.,0.)
        self.actuator=1.

    def advance(self,command,dt):
        code,self.heading,applied=motor(command,200,0,self.heading,cap=255)
        self.turns.append((self.t+.165,code/255*self.actuator,applied['heading']))
        old=self.v[:]
        turn=0.
        h=dt/10
        for _ in range(10):
            while self.turns and self.turns[0][0]<=self.t:
                _,self.power,angle=self.turns.pop(0)
                if self.power:
                    self.target=angle
            change=math.remainder(self.target-self.yaw,math.tau)
            dyaw=math.copysign(min(abs(change),math.radians(620)*h),change)
            turn+=dyaw
            self.yaw=math.remainder(self.yaw+dyaw,math.tau)
            free,tau=(.88,.18) if self.body=='yin' else (1.04,.23)
            speed=free*getattr(self,'power',0.)*self.traction
            for k,axis in enumerate((math.cos(self.yaw),math.sin(self.yaw))):
                self.v[k]+=(speed*axis-self.v[k])*(1-math.exp(-h/tau))+self.kick[k]/10
                self.p[k]+=h*self.v[k]
                if abs(self.p[k])>self.extent[k]:
                    self.hits+=1
                    self.p[k]=math.copysign(self.extent[k],self.p[k])
                    self.v[k]*=-.18
            self.t+=h
        self.kick=(0.,0.)
        c,s=math.cos(self.yaw),math.sin(self.yaw)
        ax,ay=[(a-b)/dt/9.80665 for a,b in zip(self.v,old)]
        def noisy(x,sigma):
            return x+self.rng.gauss(0,sigma)
        return dict(t=self.t,position=[noisy(x,.001) for x in self.p],
                    velocity=[noisy(x,.003) for x in self.v],
                    accelerometer=dict(x=noisy(ay*c-ax*s,.01),y=noisy(-ax*c-ay*s,.01),z=noisy(1,.01)),
                    gyroscope=dict(x=noisy(0,1),y=noisy(0,1),z=noisy(math.degrees(turn/dt),1)),
                    attitude=dict(yaw=math.degrees(self.yaw),pitch=0,roll=0),command=applied)


def life(call,seed,frames,*,tide=False,model=Floor,cut=None,record=False,probes=None,states=None,
         tail=20,traction=None,twins=None,intervals=None):
    # Independent sensor clocks and delayed light acknowledgements.
    worlds=[model(name,seed+100*i) for i,name in enumerate(NAMES)]
    rng=random.Random(seed)
    cmds=[dict(speed=0.,heading=0.) for _ in NAMES]
    lights=[None,None]
    pending=[None,None]
    results=[[],[]]
    inputs=[[],[]]
    def interval(i):
        return rng.uniform(.09,.13 if not i else .11)
    due=[interval(i) for i in range(2)]
    for i in range(2):
        call(id=i,reset=True,tide=tide,cut=cut or {})
    while min(due)<math.inf:
        i=due.index(min(due))
        a=worlds[i]
        t=due[i]
        tick=len(results[i])
        prev=a.hits
        if twins is not None and tick==frames-tail:
            twins[i]=(copy.deepcopy(a),copy.deepcopy(cmds[i]))
        if model is Floor:
            a.traction=traction(tick) if traction else (1.,.51,1.14,1.)[int(4*tick/frames)]
        shadow=None
        if probes is not None and tick>=72 and tick%8==0:
            clone=copy.deepcopy(a)
            theta=math.atan2(-a.p[1],-a.p[0])
            clone.kick=(.24*math.cos(theta),.24*math.sin(theta))
            shadow=clone.advance(cmds[i],t-a.t)
        if intervals is not None and tick>=frames-tail:
            intervals[i].append(t-a.t)
        sample=a.advance(cmds[i],t-a.t)
        for j in range(2):
            if pending[j] and pending[j][0]<=t:
                lights[j]=pending[j][1]
                pending[j]=None
        own=lights[i] or {}
        sample['light']=dict(panel=not i,own=own.get('rgb'),ack=own.get('id'),
                             displayed=own.get('line'),peer=(lights[1-i] or {}).get('rgb'))
        if shadow:
            probes[i][tick]=dict(shadow,light=sample['light'])
        if states is not None and tick==frames-tail:
            states[i]=call(id=i,save=True)
        c=call(id=i,sample=sample)
        if record:
            inputs[i].append(sample)
        cmds[i]=c
        if pending[i] is None:
            ink=c['ink']
            if i:
                ink=dict(ink,rgb=ink['rgb'][:3]+[0,0,ink['rgb'][5]])
            pending[i]=(t+(.21 if i==0 else .08),ink)
        results[i].append((sample,c,a.hits-prev))
        due[i]=t+interval(i) if tick+1<frames else math.inf
    return results,inputs


def summary(rows):
    motors=[motor(c,200,0,0,cap=255)[:2] for s,c,h in rows]
    moving=[j for j,(s,c,h) in enumerate(rows) if j and math.hypot(*s['velocity'])>.035]
    mid=[j for j in moving if motors[j][0] and motors[j-1][0]]
    def changed(j):
        return abs(math.remainder(motors[j][1]-motors[j-1][1],360))>=2
    mix=[c['mix'] for s,c,h in rows if 'mix' in c]
    return dict(frames=len(rows),moving=len(moving),interior=sum(0<v<255 for v,a in motors),
        codes=len(set(v for v,a in motors)),motorSpan=[min(v for v,a in motors),max(v for v,a in motors)],
        slew=round(sum(abs(math.remainder(motors[j][1]-motors[j-1][1],360)) for j in mid)/max(1,len(mid)),2),
        turns=sum(changed(j) for j in mid),
        simultaneous=sum(changed(j) and motors[j][0]!=motors[j-1][0] and
            rows[j][1]['ink']['rgb']!=rows[j-1][1]['ink']['rgb'] for j in mid),
        writes=sum(rows[j][1].get('write') is not None for j in moving),
        tiles=len({tuple(math.floor(x/.05) for x in s['position']) for s,c,h in rows}),
        quadrants=len({angle//90 for v,angle in motors if v}),
        contacts=sum(bool(h) for s,c,h in rows),
        spans={k:round(max(m[k] for m in mix)-min(m[k] for m in mix),4)
               for k in mix[0]} if mix else {})


if __name__=='__main__':
    with worker(grow()) as call:
        for rs in life(call,71,180)[0]:
            print(summary(rs),flush=True)
