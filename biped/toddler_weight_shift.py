"""Can coordinated joint targets free a hand from the four-contact tuck?"""
import argparse
import json
from pathlib import Path
import numpy as np
import mujoco
from toddler_palm_lift_probe import PARAMETERS
from toddler_kneel_probe import kneel_pose, register, allocation, floor_contacts
from toddler_four_support_probe import lowest_point
from toddler_stance_probe import initial_velocity
from toddler_tripod_probe import mirrored_torques
from toddler_body_probe import reflected_joint
from toddler_palm_reposition_probe import capture
from spatial_body import SpatialBody
from human_spatial_demo import POINTS, points

NAMES = ('hip_pitch','hip_roll','hip_yaw','spine_roll','spine_pitch','spine_yaw',
         'right_shoulder_roll','right_shoulder_pitch','right_elbow','left_shoulder_pitch','left_elbow')
SCALE = np.array([14,12,12,10,6,8,12,14,16,22,25])
LOW = [-25,-24,-35,-18,-7,-15,-15,-35,-35,0,0]
HIGH = [35,24,35,18,20,15,40,40,40,60,80]


class Trial:
    def __init__(self, return_advance=0.0, release_end=1.39, duration=3.0, touch=False):
        if duration < 3:
            raise ValueError("Recovery scoring requires at least three seconds")
        if not .97 < release_end <= 3:
            raise ValueError("Shift release must finish after onset and within the trial")
        if not 0 <= return_advance <= .24:
            raise ValueError("Return must start after the palm lift ramp")
        if touch:
            from toddler_touch_probe import build_body
            b = build_body(touch=True)
        else:
            b = SpatialBody(morphology='toddler')
        self.b = b
        if touch:
            from toddler_touch import SupportTouch
            self.touch = SupportTouch(b.model)
        else:
            self.touch = None
        self.groups = register(b)
        if not kneel_pose(b, PARAMETERS):
            raise ValueError('tuck unavailable')
        m, d = b.model, b.data
        self.start = d.qpos.copy()
        self.up = d.body('pelvis').xmat.reshape(3,3)[:,2].copy()
        self.com = d.subtree_com[m.body('pelvis').id].copy()
        preload = allocation(b, floor_contacts(b,self.groups)[0])['vertical']['torque_nm']
        self.names = sorted(b.actuators, key=b.actuators.get)
        ids = [b.joints[n] for n in self.names]
        self.q, self.v = m.jnt_qposadr[ids], m.jnt_dofadr[ids]
        self.bias = np.array([preload[n] for n in self.names])
        self.cap = m.actuator_ctrlrange[:,1]
        self.kd = .3 * np.sqrt(m.qpos0[2]/abs(m.opt.gravity[2]))
        self.weight = float(m.body_mass.sum()*abs(m.opt.gravity[2]))
        self.dt = m.opt.timestep
        self.time = np.arange(round(duration/self.dt)+1)*self.dt

        def ramp(a,b):
            u = np.clip((self.time-a)/(b-a),0,1)
            return (u*u*(3-2*u))[:,None]
        self.shift = ramp(.16,.58)-ramp(.97,release_end)
        self.lift = ramp(.48,.70)-ramp(.94-return_advance,1.16-return_advance)
        self.brake = ramp(1.02,1.18)-ramp(1.18,1.34)
        self.place = ramp(.74,.94)-ramp(.94,1.22)
        self.landing = (ramp(.74,.90)-ramp(.90,1.11), ramp(.90,1.11)-ramp(1.11,1.39))
        self.planted_hold = ramp(1.40,1.80)

    def run(self, x, seed=101, flip=False, mode='both', test=False, hip_pulse=0.,
            diagnostic=None, placement_pitch=0., landing=None, full=False, planted=None,
            pressure_response=None, gyro_response=None, hold_gains=(1., 1.), alternate_at=None,
            first_bias_scale=1., intermediate_scales=()):
        if len(intermediate_scales) and (planted is None or alternate_at is None):
            raise ValueError("Intermediate offsets require planted and alternating targets")
        if first_bias_scale != 1. and (planted is None or alternate_at is None):
            raise ValueError("Scaling the first shoulder bias requires a planted target and two attempts")
        feedback = pressure_response is not None or gyro_response is not None
        if feedback and self.touch is None:
            raise ValueError("Feedback requires the instrumented toddler")
        b = self.b
        m,d = b.model,b.data
        mujoco.mj_resetData(m,d)
        d.qpos[:] = self.start
        d.qvel[:] = initial_velocity(b,seed,flip)
        hp,hr,hy,sr,sp,sy,roll,pitch,elbow,lp,le = x
        shift = dict(right_hip_pitch=hp,left_hip_pitch=hp,right_hip_roll=hr,left_hip_roll=-hr,
                     right_hip_yaw=hy,left_hip_yaw=-hy,right_shoulder_roll=roll,
                     right_shoulder_pitch=pitch,right_elbow=elbow)
        for level in ('lower','upper'):
            shift.update({f'spine_{level}_roll':sr,f'spine_{level}_pitch':sp,f'spine_{level}_yaw':sy})
        def offsets(values):
            values = mirrored_torques(values,flip)
            return np.deg2rad([values.get(n,0) for n in self.names])
        targets = self.start[self.q] + self.shift*offsets(shift)*(mode!='lift')
        targets += self.lift*offsets(dict(left_shoulder_pitch=lp,left_elbow=le))*(mode!='shift')
        if hip_pulse:
            targets += self.brake*offsets(dict(right_hip_roll=hip_pulse, left_hip_roll=-hip_pulse))
        if placement_pitch:
            targets += self.place*offsets(dict(left_shoulder_pitch=placement_pitch))
        if landing is not None:
            for wave, (pitch, roll, bend) in zip(self.landing, np.asarray(landing).reshape(2, 3)):
                targets += wave*offsets(dict(left_shoulder_pitch=pitch,
                                             left_shoulder_roll=roll, left_elbow=bend))
        if planted is not None:
            targets += self.planted_hold*offsets(dict(right_shoulder_pitch=planted[0],
                                                      right_shoulder_roll=planted[1]))
        side = 'right' if flip else 'left'
        palm = side+'_palm'
        force = np.zeros(6)
        pelvis = d.body('pelvis')
        frames = []
        correction = np.zeros(len(self.names))
        stiffness, damping = hold_gains
        kp = 1.5*(1 + self.planted_hold[:, 0]*(stiffness-1))
        kd = self.kd*(1 + self.planted_hold[:, 0]*(damping-1))
        if alternate_at is not None:
            swap = round(alternate_at/self.dt)
            scales = (first_bias_scale, *intermediate_scales, 1.)
            if alternate_at < 3 or (len(scales)-1)*swap + round(3/self.dt) >= len(targets):
                raise ValueError("Each attempt needs at least three seconds")
            # Mirror the original command, never the body or its state.
            reflected = [reflected_joint(name) for name in self.names]
            columns = [self.names.index(name) for name, _ in reflected]
            signs = np.array([sign for _, sign in reflected])
            u = np.clip((self.time[:swap]-alternate_at+.40)/.40, 0, 1)
            blend = u*u*(3-2*u)
            template = targets.copy()
            base_kp, base_kd = kp.copy(), kd.copy()
            for index, scale in enumerate(scales):
                last = index == len(scales)-1
                block = slice(index*swap, None if last else (index+1)*swap)
                count = len(targets[block])
                command = template[:count].copy()
                if scale != 1.:
                    bias = offsets(dict(right_shoulder_pitch=planted[0], right_shoulder_roll=planted[1]))
                    command += (scale-1.)*self.planted_hold[:count]*bias
                targets[block] = command[:, columns]*signs if index%2 else command
                kp[block], kd[block] = base_kp[:count], base_kd[:count]
                if not last:
                    targets[block] += blend[:,None]*(self.start[self.q]-targets[block])
                    kp[block] += blend*(base_kp[0]-kp[block])
                    kd[block] += blend*(base_kd[0]-kd[block])
        self.clipped_ticks = 0
        for i,target in enumerate(targets):
            if alternate_at is not None and i and i % swap == 0 and i//swap < len(scales):
                side = 'left' if side == 'right' else 'right'
                palm = side+'_palm'
            if feedback:
                target = target + correction
            if diagnostic is not None:
                diagnostic(self, i, target)
            # Vectorized toddler_stance_probe.posture_servo
            torque = (kp[i]*(target-d.qpos[self.q])-kd[i]*d.qvel[self.v])*self.cap+self.bias
            if i*self.dt >= 1.4 and np.any(np.abs(torque) > self.cap):
                self.clipped_ticks += 1
            d.ctrl[:] = np.clip(torque,-self.cap,self.cap)
            if test or i%10==0:
                mujoco.mj_forward(m,d)
                loads,extra,_ = capture(b,self.groups,side,self.weight,force)
                up = pelvis.xmat.reshape(3,3)[:,2]
                com = d.subtree_com[pelvis.id]-self.com
                f = dict(t=round(i*self.dt,5), loads=loads, hand=loads[palm],
                         support=min(v for k,v in loads.items() if k!=palm),
                         gap=lowest_point(b,b.hands[side]),extra=extra,
                         tilt=float(np.arccos(np.clip(up@self.up,-1,1))), drop=float(self.start[2]-d.qpos[2]),
                         shift=float(com[1]*(1 if flip else -1)),back=float(-com[0]))
                if self.touch is not None and i%10==0:
                    from toddler_touch import support_groups
                    f['touch_n'] = support_groups(self.touch.read(d))
                    f['gyro_rad_s'] = b.vestibular()['gyro'].tolist()
                    if feedback:
                        # Physical joint targets in radians, held until the next sensory tick.
                        command = {} if pressure_response is None else dict(
                            pressure_response(f['t'], f['touch_n']))
                        if gyro_response is not None:
                            for name, value in gyro_response(f['t'], f['gyro_rad_s']).items():
                                command[name] = command.get(name, 0.) + value
                        f['response_rad'] = command
                        correction[:] = [command.get(name, 0.) for name in self.names]
                if test and i%10==0:
                    pts = points(b)
                    f['points'] = [pts[n].round(5).tolist() for n in POINTS]
                frames.append(f)
            if not (test or full) and i*self.dt>=1.2:
                break
            if i+1<len(targets):
                b.step()
        return frames


def loss(frames):
    penalties = []
    for f in frames:
        p = max(0,.065-f['support'])*12 + 2*bool(f['extra']) + max(0,f['tilt']-.34)*3 + max(0,f['drop']-.06)*20
        if .72<=f['t']<=.94:
            p += 4*f['hand'] + 22*max(0,.018-f['gap'])
        penalties.append(p)
    return float(max(penalties)+4*np.mean(penalties))


def search(trial, file):
    rng = np.random.default_rng(101)
    mean = np.array([8,0,0,5,0,0,8,0,0,24,35])
    sd = SCALE
    best = []
    for gen in range(18):
        for x in np.clip(rng.normal(mean,sd,(28,len(mean))),LOW,HIGH):
            frames = trial.run(x)
            cost = loss(frames)
            best.append((cost,x))
            file.write(json.dumps([gen,cost,x.tolist()])+'\n')
        best.sort(key=lambda pair:pair[0])
        elite = np.array([x for _,x in best[:8]])
        mean = elite.mean(0)
        sd = np.maximum(SCALE*.045,elite.std(0)*1.1)
        print(gen,best[0][0],best[0][1].round(2),flush=True)
        file.flush()
        if best[0][0]==0:
            break


def summarize(frames,dt):
    start = None
    duration = 0.
    interval = None
    def safe(f):
        return not f['extra'] and f['tilt']<=.45 and f['drop']<=.08

    for f in frames:
        if not safe(f) or f['support']<=.01:
            break
        if f['gap']>=.003 and f['hand']<=.01:
            if start is None:
                start = f['t']
            if f['t']-start>duration:
                duration = f['t']-start
                interval = [start,f['t']]
        else:
            start = None
    returned = float(np.mean([min(f['loads'].values())>.01 for f in frames if f['t']>=2.7]))
    return dict(seconds=round(duration,5),interval=interval,freed=round(duration/dt)*dt>=.16,
                returned_fraction=returned,recovered=returned>=.8 and all(map(safe,frames)),
                peak_gap=max(f['gap'] for f in frames),
                first_loss=next((f['t'] for f in frames if f['support']<=.01),None),
                first_extra=next((f['t'] for f in frames if f['extra']),None))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--search',type=Path,required=True,help='Existing search or new output path')
    parser.add_argument('--out',type=Path,required=True)
    args = parser.parse_args()
    trial = Trial()
    if not args.search.exists():
        with args.search.open('x') as file:
            search(trial,file)
    with args.search.open() as file:
        generation,cost,x = min(map(json.loads,file),key=lambda z:z[1])
    runs = []
    for mode in ('both','lift','shift'):
        for seed in (6131,6133,6137):
            for flip in (False,True):
                frames = trial.run(x,seed,flip,mode,True)
                run = dict(seed=seed,side='right' if flip else 'left',mode=mode,
                           **summarize(frames,trial.dt))
                print(run,flush=True)
                runs.append(dict(**run,frames=frames[::10]))
    with args.out.open('x') as file:
        json.dump(dict(degrees=dict(zip(NAMES,x)),generation=generation,cost=cost,
                       points=POINTS,dt=trial.dt,runs=runs),file,allow_nan=False)


if __name__=='__main__':
    main()
