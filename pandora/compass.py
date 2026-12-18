"""Short-roll response model. World state stays on the examiner's side."""
import math
import random

from sphero.hardware import encode


# Approximate cumulative locator displacement (m) at 100 ms intervals
# after a 200 ms full roll. Each half-pulse adds a delayed increment.
# Opposite signed increments represent the measured settling recoil.
PROFILES={'yin':(0,.001,.026,.039,.033,.024),
          'yang':(0,0,.020,.050,.060,.055)}


class Arena:
    def __init__(self,body,seed,extent=(.24,.17)):
        self.rng=random.Random(seed)
        self.body=body
        self.extent=extent
        self.p=[0.,0.]
        self.v=[0.,0.]
        self.yaw=self.target=0.
        self.turns=[]
        self.t=0.
        self.heading=0
        self.history=[]
        self.hits=0
        self.kernel=[]
        prev=0.
        for u in PROFILES[body]:
            self.kernel.append(u-prev-(self.kernel[-1] if self.kernel else 0))
            prev=u
        # Finish the impulse so its integral is half the observed travel.
        self.kernel.append(prev/2-sum(self.kernel))

    def advance(self,command,dt,*,noise=True):
        motor,self.heading,applied=encode(command,200,0,self.heading,cap=255)
        angle=applied['heading']
        if motor and (not self.turns or self.turns[-1][1]!=angle):
            self.turns.append((self.t+.165,angle))
        end=self.t+dt
        cursor=self.t
        turn=0.
        while cursor<end:
            while self.turns and self.turns[0][0]<=cursor:
                self.target=self.turns.pop(0)[1]
            until=min(end,self.turns[0][0]) if self.turns else end
            delta=math.remainder(self.target-self.yaw-turn,math.tau)
            turn+=math.copysign(min(abs(delta),(until-cursor)*math.radians(620)),delta)
            cursor=until
        self.yaw=math.remainder(self.yaw+turn,math.tau)
        self.history.append((self.t,dt,motor/255,angle))
        self.history=[h for h in self.history if h[0]+.7>self.t]
        move=[0.,0.]
        for start,width,strength,bearing in self.history:
            for i,k in enumerate(self.kernel):
                a=start+i*.1
                overlap=max(0,min(a+.1,end)-max(a,self.t))
                step=k*overlap/.1*width/.1*strength
                move[0]+=step*math.cos(bearing)
                move[1]+=step*math.sin(bearing)
        old=self.v[:]
        for i,bound in enumerate(self.extent):
            target=self.p[i]+move[i]
            if abs(target)>bound:
                self.hits+=1
                target=math.copysign(bound,target)-.18*(target-math.copysign(bound,target))
            self.v[i]=(target-self.p[i])/dt
            self.p[i]=target
        self.t=end
        c,s=math.cos(self.yaw),math.sin(self.yaw)
        ax,ay=[(a-b)/dt/9.80665 for a,b in zip(self.v,old)]
        def jitter(scale):
            return self.rng.gauss(0,scale) if noise else 0
        return dict(t=end,position=[v+jitter(.001) for v in self.p],
                    velocity=[v+jitter(.003) for v in self.v],
                    accelerometer=dict(x=ay*c-ax*s+jitter(.01),y=-ax*c-ay*s+jitter(.01),z=1+jitter(.01)),
                    attitude=dict(yaw=math.degrees(self.yaw),pitch=0,roll=0),
                    gyroscope=dict(x=jitter(1),y=jitter(1),z=math.degrees(turn/dt)+jitter(1)),
                    command=applied)


def practice(board,body=None):
    """Unlabelled headings. Only speed response and elapsed ticks reach inquiry."""
    rng=random.Random(3109)
    histories=[]
    for seed in range(96):
        arena=Arena(body or ('yin','yang')[seed%2],seed)
        rows=[]
        for tick in range(0,120,6):
            heading=rng.uniform(-math.pi,math.pi)
            strength=rng.uniform(0,255)/200
            peak=0.
            for i in range(6):
                r=arena.advance(dict(speed=strength if i<2 else 0,heading=heading),.1)
                peak=max(peak,math.hypot(*r['velocity']))
            rows.append([tick,int(peak>=board['body']['response'])])
        histories.append(rows)
    return histories


def trial(body,seed,frames=900):
    from .bolt_trial import controller
    arena=Arena(body,seed)
    command=dict(speed=0.,heading=0.)
    headings=[]
    directions=set()
    travel=0.
    with controller(live=True,chorus=True) as step:
        for i in range(frames):
            dt=arena.rng.uniform(.09,.13 if body=='yin' else .11)
            sample=arena.advance(command,dt)
            if math.hypot(*arena.v)>.035:
                # Count mid-quadrant motion, excluding axes and jitter.
                u=math.degrees(math.atan2(arena.v[1],arena.v[0]))%360
                if 5<u%90<85:
                    directions.add(int(u//90))
            travel+=math.hypot(*arena.v)*dt
            command=step(sample,i)
            if command['speed']:
                headings.append(encode(command,200,0,0,cap=255)[1])
    return dict(body=body,seed=seed,distinct=len(set(headings)),
                quadrants=sorted({h//90 for h in headings}),
                motionQuadrants=sorted(directions),
                oblique=len({h for h in headings if h%45}),
                contactFrames=arena.hits,travel_m=round(travel,3))


def run():
    return [trial(b,s) for b in PROFILES for s in (71,83,97)]


if __name__=='__main__':
    import json
    print(json.dumps(run(),indent=2))
