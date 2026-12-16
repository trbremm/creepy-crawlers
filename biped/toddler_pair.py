"""Fixed four-support reference, extracted from the two-lift lab trials.

Joint positions and rates drive a timed servo. Contact loads only score the run.
This body is separate from the upright growth school.
"""
import json
from pathlib import Path

import mujoco
import numpy as np

from human_spatial_demo import POINTS, opposite, points
from spatial_body import SpatialBody



def reflected_joint(name):
    if name.startswith('left_'):
        return 'right_' + name.removeprefix('left_'), 1
    if name.startswith('right_'):
        return 'left_' + name.removeprefix('right_'), 1
    return name, -1 if name.endswith(('_roll', '_yaw')) else 1


def initial_velocity(body, seed, reflected):
    source = np.random.default_rng(seed).normal(0, .005, body.model.nv)
    if not reflected:
        return source
    velocity = source.copy()
    velocity[:6] *= [1, -1, 1, -1, 1, -1]
    for name, joint in body.joints.items():
        dof = body.model.jnt_dofadr[joint]
        source_dof = body.model.jnt_dofadr[body.joints[opposite(name)]]
        reverse = opposite(name) == name and name.endswith(("_roll", "_yaw"))
        velocity[dof] = (-1 if reverse else 1) * source[source_dof]
    return velocity


def lowest_point(body, geom):
    half_size = body.model.geom_size[geom]
    vertical = body.data.geom_xmat[geom].reshape(3, 3)[2] * half_size
    geom_type = body.model.geom_type[geom]
    extent = (np.sum(np.abs(vertical)) if geom_type == mujoco.mjtGeom.mjGEOM_BOX
              else np.linalg.norm(vertical))
    return float(body.data.geom_xpos[geom, 2] - extent)


def set_angles(body, values):
    for name, degrees in values.items():
        joint = body.joints[name]
        angle = np.deg2rad(degrees)
        lower, upper = body.model.jnt_range[joint]
        assert lower <= angle <= upper, (name, degrees)
        body.data.qpos[body.model.jnt_qposadr[joint]] = angle


SIDES = ("right", "left")


KNEE_REGION_M = .06


SIDE_GROUPS = tuple(f"{side}_{region}" for region in ("palm", "rear") for side in SIDES)


def register(body):
    support_map = {geom: (f"{side}_palm", "hand", None) for side, geom in body.hands.items()}
    for side in SIDES:
        knee = body.joints[f"{side}_knee"]
        for segment in ("thigh", "shin"):
            geom = int(body.model.body(f"{side}_{segment}").geomadr[0])
            support_map[geom] = (f"{side}_rear", segment, knee)
    return support_map


def floor_contacts(body, support_map):
    groups = {name: [] for name in SIDE_GROUPS}
    extra = set()
    for index, contact in enumerate(body.data.contact):
        if contact.geom1 == body.floor:
            geom = int(contact.geom2)
        elif contact.geom2 == body.floor:
            geom = int(contact.geom1)
        else:
            continue
        if geom not in support_map:
            extra.add(body.model.body(body.model.geom_bodyid[geom]).name)
            continue
        group, segment, knee = support_map[geom]
        distance = None if knee is None else float(np.linalg.norm(contact.pos - body.data.xanchor[knee]))
        if distance is not None and distance > KNEE_REGION_M:
            extra.add(f"{group}_{segment}_away_from_knee")
            continue
        groups[group].append((index, geom, segment, distance))
    return groups, sorted(extra)


def capsule_bottom(body, geom):
    model, data = body.model, body.data
    radius, half_length = model.geom_size[geom, :2]
    return float(data.geom_xpos[geom, 2] - radius - half_length * abs(data.geom_xmat[geom, 8]))


def kneel_pose(body, parameters):
    """Set a candidate from sagittal angles, then bring all four patches down."""
    pelvis, thigh, shin, (spine_lower, spine_upper), elbow = parameters
    data = body.data
    mujoco.mj_resetData(body.model, data)
    mujoco.mju_axisAngle2Quat(data.qpos[3:7], np.array([0., 1., 0.]), np.deg2rad(pelvis))
    angles = {"spine_lower_pitch": spine_lower, "spine_upper_pitch": spine_upper, "neck_pitch": -35}
    for side in SIDES:
        angles.update({f"{side}_hip_pitch": pelvis - thigh, f"{side}_knee": thigh - shin,
                       f"{side}_ankle_pitch": 15, f"{side}_elbow": elbow})
    for name, value in angles.items():
        bounds = np.rad2deg(body.model.jnt_range[body.joints[name]])
        if not bounds[0] <= value <= bounds[1]:
            return False
    set_angles(body, angles)
    rear_geoms = [int(body.model.body(f"right_{segment}").geomadr[0]) for segment in ("thigh", "shin")]

    def palm_gap(shoulder):
        set_angles(body, {f"{side}_shoulder_pitch": shoulder for side in SIDES})
        mujoco.mj_kinematics(body.model, data)
        rear_bottom = min(capsule_bottom(body, geom) for geom in rear_geoms)
        return lowest_point(body, body.hands["right"]) - rear_bottom, rear_bottom

    # Find all height matches. Select the lower shoulder rotation if both
    # forward and backward arm extension could reach the floor.
    shoulders = np.linspace(-54, 164, 15)
    gaps = [palm_gap(shoulder)[0] for shoulder in shoulders]
    bracket = next(((lo, hi, gap) for lo, hi, gap, following in
                    zip(shoulders, shoulders[1:], gaps, gaps[1:]) if gap * following <= 0), None)
    if bracket is None:
        return False
    lo, hi, low_gap = bracket
    for _ in range(20):
        median = (lo + hi) / 2
        if palm_gap(median)[0] * low_gap > 0:
            lo = median
        else:
            hi = median
    _, rear_bottom = palm_gap((lo + hi) / 2)
    data.qpos[2] -= rear_bottom + .0005
    mujoco.mj_forward(body.model, data)
    return True


def allocation(body, contacts):
    """Static balanced allocation and friction counterfactual, from physics only."""
    model, data = body.model, body.data
    jacobians = {}
    centers = {}
    for group, points in contacts.items():
        for index, geom, _, _ in points:
            point = data.contact[index].pos.copy()
            point[2] = 0
            jacobian = np.zeros((3, model.nv))
            mujoco.mj_jac(model, data, jacobian, None, point, int(model.geom_bodyid[geom]))
            centers.setdefault(group, []).append(point)
            jacobians.setdefault(group, []).append(jacobian)
    front = np.mean([point[0] for group in centers if group.endswith("_palm") for point in centers[group]])
    rear = np.mean([point[0] for group in centers if group.endswith("_rear") for point in centers[group]])
    center = data.subtree_com[model.body("pelvis").id, 0]
    if front - rear < .05 or not rear < center < front:
        return None

    weight = float(model.body_mass.sum() * abs(model.opt.gravity[2]))
    palm_fraction = float((center - rear) / (front - rear))
    force_from_joint = data.qfrc_bias - data.qfrc_passive
    paired_fore_aft = np.zeros(model.nv)
    vertical = np.zeros(model.nv)
    friction_bounds = []
    for group, matrices in jacobians.items():
        jacobian = np.mean(matrices, axis=0)
        front_group = group.endswith("_palm")
        normal = .5 * weight * (palm_fraction if front_group else 1 - palm_fraction)
        vertical += normal * jacobian[2]
        paired_fore_aft += jacobian[0] * (1 if front_group else -1)
        geom_friction = min(min(model.geom_friction[geom, 0], model.geom_friction[body.floor, 0])
                            for _, geom, _, _ in contacts[group])
        friction_bounds.append(normal * geom_friction)

    support_torque = force_from_joint - vertical
    if max(np.abs(support_torque[:6])) > 1e-8 or max(np.abs(paired_fore_aft[:6])) > 1e-8:
        return None
    names = list(body.actuators)
    dofs = [model.jnt_dofadr[body.joints[name]] for name in names]
    caps = np.array([model.actuator_ctrlrange[body.actuators[name], 1] for name in names])

    def summarize(torque, force):
        usage = np.abs(torque[dofs]) / caps
        peak = int(np.argmax(usage))
        return {"limit_fraction": float(usage[peak]), "limiting_joint": names[peak],
                "fore_aft_per_palm_n": float(force), "torque_nm": dict(zip(names, torque[dofs].tolist()))}

    vertical_result = summarize(support_torque, 0)
    friction_limit = min(friction_bounds)
    force_levels = np.linspace(-friction_limit, friction_limit, 101)
    usage = (support_torque[dofs][None, :] - force_levels[:, None] * paired_fore_aft[dofs]) / caps
    friction_force = force_levels[np.argmin(np.max(np.abs(usage), axis=1))]
    friction_result = summarize(support_torque - friction_force * paired_fore_aft, friction_force)
    return {"front_fraction": palm_fraction, "fore_aft_span_m": float(front - rear),
            "vertical": vertical_result, "friction": friction_result}


PARAMETERS = (65, 10, 129, (-8, -8), 45)


def mirrored_torques(torques, reflected):
    if not reflected:
        return torques
    return {other: sign * torque for joint, torque in torques.items()
            for other, sign in (reflected_joint(joint),)}


def capture(body, support_map, side, weight, frame_force):
    groups, extra = floor_contacts(body, support_map)
    loads = dict.fromkeys(groups, 0.)
    palm_friction = []
    for group, patches in groups.items():
        for index, _, _, _ in patches:
            mujoco.mj_contactForce(body.model, body.data, index, frame_force)
            loads[group] += float(frame_force[0] / weight)
            if group == f"{side}_palm":
                palm_friction.append(float(body.data.contact[index].friction[0]))
    return loads, extra, min(palm_friction, default=None)


NAMES = ('hip_pitch','hip_roll','hip_yaw','spine_roll','spine_pitch','spine_yaw',
         'right_shoulder_roll','right_shoulder_pitch','right_elbow','left_shoulder_pitch','left_elbow')


class Trial:
    def __init__(self, return_advance=0.0, release_end=1.39, duration=3.0, touch=False):
        if duration < 3:
            raise ValueError("Recovery scoring requires at least three seconds")
        if not .97 < release_end <= 3:
            raise ValueError("Shift release must finish after onset and within the trial")
        if not 0 <= return_advance <= .24:
            raise ValueError("Return must start after the palm lift ramp")
        b = self.b = SpatialBody(morphology='toddler', toddler_touch=touch)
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
            hold_gains=(1., 1.), alternate_at=None,
            first_bias_scale=1., intermediate_scales=(), extra_frame=None, ease=None,
            third_advance=None):
        if len(intermediate_scales) and (planted is None or alternate_at is None):
            raise ValueError("Intermediate offsets require planted and alternating targets")
        if first_bias_scale != 1. and (planted is None or alternate_at is None):
            raise ValueError("Scaling the first shoulder bias requires a planted target and two attempts")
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
        if ease is not None:
            if alternate_at is None or len(intermediate_scales) != 1:
                raise ValueError("Third transfer requires exactly three lifts")
            shift_vector = offsets(shift)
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
        if third_advance is not None:
            if alternate_at is None or len(intermediate_scales) != 1:
                raise ValueError("Gain advance requires exactly three lifts")
            # Move one gain waveform 520 ms earlier. Targets retain their own clock.
            if third_advance not in ("stiffness", "damping"):
                raise ValueError(third_advance)
            gain = kp if third_advance == "stiffness" else kd
            start = 2 * swap
            lead = round(.52 / self.dt)
            gain[start:-lead] = gain[start+lead:].copy()
        self.clipped_ticks = 0
        for i,target in enumerate(targets):
            if alternate_at is not None and i and i % swap == 0 and i//swap < len(scales):
                side = 'left' if side == 'right' else 'right'
                palm = side+'_palm'
            if ease is not None and i >= 2*swap:
                local = i - 2*swap
                target -= ease(self, local) * self.shift[local] * shift_vector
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
                if test and (i % 10 == 0 or i == extra_frame):
                    pts = points(b)
                    f['points'] = [pts[n].round(5).tolist() for n in POINTS]
                frames.append(f)
            if not (test or full) and i*self.dt>=1.2:
                break
            if i+1<len(targets):
                b.step()
        return frames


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


REFERENCE = json.loads(Path(__file__).with_name("toddler_return_reference.json").read_text())


def movement(quiet=False, original=False, *, planted_bias=True):
    """Keep the original landing by default, optionally omit the planted shoulder offset."""
    x = [REFERENCE["degrees"][n] for n in NAMES]
    targets = {} if quiet else {"landing": REFERENCE["landing"]}
    if not quiet and planted_bias:
        targets["planted"] = REFERENCE["planted"]
    targets["hold_gains"] = (1,1) if original else REFERENCE["hold_gains"]
    return np.zeros(len(x)) if quiet else x, targets


def alternating_pair():
    """Two attempts in continuous physics. Use the reference return advance and >=10 s."""
    x, targets = movement()
    targets.update(alternate_at=4., first_bias_scale=.75)
    return x, targets


def assess_pair(frames, dt):
    split = round(4/dt)
    first = summarize(frames[:round(3/dt)+1], dt)
    soft = frames[round(3.6/dt):split]
    # Before the hand switch the first palm is the new supporting palm.
    intact = all(min(f["hand"], f["loads"]["left_rear"], f["loads"]["right_rear"]) > .01
                 for f in soft)
    tail = [dict(f, t=round(f["t"]-4,5)) for f in frames[split:]]
    second = summarize(tail[:round(3/dt)+1], dt)
    loaded = sum(min(f["loads"].values()) > .01 for f in tail if f["t"] >= 5.7)
    fraction = loaded / sum(f["t"] >= 5.7 for f in tail)
    violation = next((f["t"] for f in frames if f["extra"] or f["tilt"]>.45 or f["drop"]>.08), None)
    passed = (first["freed"] and first["recovered"] and intact and second["freed"]
              and second["recovered"] and fraction >= .8 and violation is None)
    return dict(first=first, second=second, soft_intact=intact, final_loaded=fraction,
                first_violation=violation, passed=passed)
