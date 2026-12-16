"""Walking reference for the free spatial toddler. All distances in metres."""
import argparse
import json
from pathlib import Path

import mujoco as mj
import numpy as np

from toddler_stance_probe import SpatialBody, foot_load, initial_velocity, posture_servo

SIDES = ("right", "left")
START, PERIOD, SWING = 1.6, .86, .48


def prepare(seed, mirror):
    body = SpatialBody(morphology="toddler")
    m, d = body.model, body.data
    # Bend both knees without moving either ankle.
    bend = .27
    d.qpos[2] -= .48 * (.42875 + .4305) * (1 - np.cos(bend))
    for side in SIDES:
        for name, angle in zip(("hip_pitch", "knee", "ankle_pitch"), (bend, -2*bend, bend)):
            d.joint(side + "_" + name).qpos[0] = angle
    d.qvel[:] = initial_velocity(body, seed, mirror)
    mj.mj_forward(m, d)
    return body


def smooth(u):
    v = np.clip(u, 0, 1)
    return v**3 * (10 + v * (6*v - 15))


def plan(body, mirror, count, stride, cut):
    m, d = body.model, body.data
    dt = m.opt.timestep
    t = np.arange(0, START + count*PERIOD + 1, dt)
    feet = np.tile([d.body(s+"_foot").xpos for s in SIDES], (len(t), 1, 1))
    right = np.full(len(t), .5)
    last = .5
    for i in range(count):
        moving = (i + int(mirror)) % 2
        u = (t - START - PERIOD*i) / SWING
        right += (moving - last) * smooth(1 + u*SWING/(PERIOD-SWING))
        last = moving
        feet[:, moving, 0] += stride * (1 if i in (0, count-1) else 2) * smooth(u)
        feet[:, moving, 2] += .022 * np.sin(np.pi*np.clip(u, 0, 1))**4
    right += (.5-last)*smooth((t-START-count*PERIOD)/(PERIOD-SWING)+1)
    load = np.column_stack((right, 1-right))
    center = (feet * load[:, :, None]).sum(axis=1)
    center[:, 0] += .018
    if cut:
        center[:, 1] = 0
    center[:, 2] = d.subtree_com[1, 2]
    # Bounded inverted pendulum solution: exponential smoothing in both directions.
    a = np.exp(-dt*np.sqrt(9.81/center[0, 2]))
    for seq in (center, center[::-1]):
        for i in range(1, len(seq)):
            seq[i] = a*seq[i-1] + (1-a)*seq[i]
    pos = np.column_stack((center, feet.reshape(len(t), 6)))
    vel = np.gradient(pos, dt, axis=0)
    return load, pos, vel, np.gradient(vel, dt, axis=0)


def command(body, loads, target, velocity, accel):
    m, d = body.model, body.data
    # Three COM tasks, pelvis attitude, two ankle poses, upper joint posture.
    jac = np.eye(m.nv)
    mj.mj_jacSubtreeCom(m, d, jac[:3], 1)
    q = d.qpos
    rhs = np.zeros(m.nv)
    rhs[:3] = accel[:3] + 36*(target[:3]-d.subtree_com[1]) + 12*(velocity[:3]-jac[:3]@d.qvel)
    rhs[3:6] = -2*625*q[4:7] - 50*d.qvel[3:6]
    rhs[18:] = -900*q[19:] - 60*d.qvel[18:]
    for i, side in enumerate(SIDES):
        foot = d.body(side+"_foot")
        j = 6+6*i
        k = slice(3+3*i, 6+3*i)
        mj.mj_jacBody(m, d, jac[j:j+3], jac[j+3:j+6], foot.id)
        rhs[j:j+3] = accel[k] + 1600*(target[k]-foot.xpos) + 80*velocity[k]
        rhs[j+3:j+6] = -3200*foot.xquat[1:]
        rhs[j:j+6] -= 80*(jac[j:j+6]@d.qvel)
    acceleration = np.linalg.solve(jac, rhs)
    torque = np.empty(m.nv)
    mj.mj_mulM(m, d, torque, acceleration)
    torque += d.qfrc_bias - d.qfrc_passive
    # Share the required floating-base wrench between the two soles.
    support = loads[0]*jac[6:12] + loads[1]*jac[12:18]
    torque -= support.T @ np.linalg.solve(support[:, :6].T, torque[:6])
    d.ctrl[:] = torque[m.jnt_dofadr[m.actuator_trnid[:, 0]]]


def trial(seed, mirror, mode, count, stride, frames=None):
    body = prepare(seed, mirror)
    m, d = body.model, body.data
    pose = body.angles()
    scale = np.sqrt(d.qpos[2]/9.81)
    weight = m.body_mass.sum()*9.81
    steps = []
    peak = 0.
    schedule = plan(body, mirror, count, stride, mode == "cut")
    len_plan = len(schedule[0])
    for tick, row in enumerate(zip(*schedule)):
        mj.mj_forward(m, d)
        if frames is not None and tick % 25 == 0:
            frames.append(d.qpos.copy())
        loads = np.array(list(foot_load(body).values())) / weight
        if body.fallen():
            break
        if mode == "hold":
            posture_servo(body, scale, pose, {})
        else:
            command(body, *row)
        peak = max(peak, float(np.max(abs(d.ctrl)/m.actuator_ctrlrange[:, 1])))
        i = int((round(d.time, 6)-START+1e-8)//PERIOD)
        if 0 <= i < count:
            moving = (i + int(mirror)) % 2
            side = SIDES[moving]
            gid = body.feet[side]
            x, _, z = d.geom_xpos[gid]
            gap = z - abs(d.geom_xmat[gid, 6:]) @ m.geom_size[gid]
            if len(steps) == i:
                steps.append(dict(side=side, start=float(x), clearance=0., landed=False))
            step = steps[i]
            if loads[moving] == 0 and loads[1-moving] >= .5:
                step["clearance"] = max(step["clearance"], float(gap))
            if step["clearance"] >= .005 and loads[moving] >= .2 and not step["landed"]:
                step.update(time=round(d.time, 4), advance=float(x)-step["start"],
                            landed=bool(x-step["start"] >= .025))
        if tick+1 < len_plan:
            body.step()
    speed = float(np.linalg.norm(d.qvel[:3]))
    return dict(seed=seed, first=SIDES[int(mirror)], mode=mode, time=round(d.time, 4),
                fell=body.fallen(), distance=float(d.qpos[0]), speed=speed,
                settled=bool(not body.fallen() and min(loads)>.2 and speed<.02),
                peak_motor_fraction=peak, steps=steps, landed=sum(s["landed"] for s in steps))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="run frozen paired comparison")
    parser.add_argument("--left", action="store_true")
    parser.add_argument("--mode", choices=["walk", "cut", "hold"], default="walk")
    parser.add_argument("--steps", type=int, default=10)
    parser.add_argument("--stride", type=float, default=.055, help="forward spacing in m")
    parser.add_argument("--out", type=Path)
    parser.add_argument("--gif", type=Path, help="single run replay, requires Pillow")
    args = parser.parse_args()
    if args.check and (args.gif or args.left or args.mode != "walk" or
                       args.steps != 10 or args.stride != .055):
        parser.error("--check uses the default gait and both sides without rendering")
    if not 2 <= args.steps <= 60 or not .03 <= args.stride <= .07:
        parser.error("choose 2-60 steps and .03-.07 m spacing")
    cases = [(11, args.left, args.mode)]
    if args.check:
        cases = [(seed, mirror, mode) for seed in (103, 137, 181)
                 for mirror in (False, True) for mode in ("walk", "cut", "hold")]
    runs = []
    frames = [] if args.gif else None
    for case in cases:
        result = trial(*case, args.steps, args.stride, frames)
        runs.append(result)
        print(result["seed"], result["first"], result["mode"], result["landed"],
              "landings", round(result["distance"], 4), "m at", result["time"],
              "s", "fell" if result["fell"] else "settled" if result["settled"] else "moving",
              flush=True)
    if args.out:
        with args.out.open("x") as f:
            json.dump(dict(mujoco=mj.__version__, stride=args.stride, count=args.steps,
                           runs=runs), f, indent=2, allow_nan=False)
    if args.gif:
        render(frames, args.gif)
    if args.check:
        for r in runs:
            passed = r["settled"] and r["distance"] > .4 and r["landed"] == 10
            if passed != (r["mode"] == "walk"):
                raise SystemExit("Prediction failed, inspect " + str(r))


def render(frames, path):
    """Replay measured poses. Floor rulers exist only in the renderer."""
    from PIL import Image
    b = prepare(11, False)
    m, d = b.model, b.data
    for i in range(m.ngeom):
        name = m.body(m.geom_bodyid[i]).name
        color = (.9, .8, .57) if name == "head" else (.84, .89, .93)
        if name.startswith("right"):
            color = (.95, .4, .16)
        elif name.startswith("left"):
            color = (.08, .73, .78)
        m.geom_rgba[i, :3] = color
    m.geom_rgba[b.floor, :3] = (.14, .2, .28)
    m.vis.headlight.ambient[:] = .6
    m.vis.headlight.diffuse[:] = .8
    cam = mj.MjvCamera()
    mj.mjv_defaultCamera(cam)
    cam.azimuth, cam.elevation, cam.distance = 132, -10, 1.53
    images = []
    with mj.Renderer(m, 400, 480) as renderer:
        for pose in frames:
            d.qpos[:] = pose
            mj.mj_forward(m, d)
            cam.lookat[:] = (np.clip(pose[0], .25, max(.25, frames[-1][0]-.25)), 0, .45)
            renderer.update_scene(d, camera=cam)
            scene = renderer.scene
            for n in range(-8, int(frames[-1][0]*10)+10):
                mj.mjv_initGeom(scene.geoms[scene.ngeom], mj.mjtGeom.mjGEOM_BOX,
                                np.array([.0015, .45, .0002]), np.array([n*.1, 0., 0.]),
                                np.eye(3).ravel(), np.array([.3, .4, .5, 1.], dtype=np.float32))
                scene.ngeom += 1
            images.append(Image.fromarray(renderer.render()).quantize(96))
    with path.open("xb") as f:
        images[0].save(f, format="GIF", save_all=True, append_images=images[1:],
                       duration=50, loop=0)


if __name__ == "__main__":
    main()

