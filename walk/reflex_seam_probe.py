"""Record a local obstacle reflex and replay its arrows through a shelf join."""

from copy import copy
from datetime import datetime, timezone
from itertools import product
import json
from pathlib import Path
import sys

import numpy as np
import torch

import crawl_obst as obstacle

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "library"))
import density
import lib
import port

crawl = obstacle.crawl
TICKS = 200
ANGLES = (-55, -30, 0, 30, 55, None)
DENSITIES = (0.5, 1, 2, 3)
LANES = ("silent", "touch", "reflex", "actuation", "motion", "plain",
         "half", "half_return", "equal_plain", "equal_half")


def rotation(theta):
    c, s = np.cos(theta), np.sin(theta)
    return np.array([[c, s], [-s, c]])


def fixture(angle):
    if angle is None:
        return np.empty((0, 3))
    radius = 2.0
    reach = radius + obstacle.RB
    angle = np.deg2rad(angle)
    return np.array([[1.1 + reach * np.cos(angle), reach * np.sin(angle), radius]])


def record(variant, angle, phase, seed_base=1_389_800, dodge=None,
           phase_shift=0.0, steer_gain=None, steer_pulse=None):
    with np.load(HERE / "runs" / f"obst_lego_6_{variant}_ft_ray.npz") as saved:
        weights = saved["theta"]
    seed = seed_base + phase
    world = fixture(angle)
    env = crawl.Crawler(6)
    leg, body = env.reset(seed)
    ctrl = obstacle.LegObst()
    ctrl.reset(weights, np.random.default_rng(seed + 1), env)
    ctrl.phi += phase * np.pi / 2 + phase_shift
    data = []
    trace = np.zeros(2)
    for tick in range(TICKS):
        target = np.array([40.0, 0.0]) - env.pos
        cmd = float(np.clip(obstacle.wrap(np.arctan2(target[1], target[0]) - env.th)
                            / (np.pi / 2), -1, 1))
        old_frame = rotation(env.th)
        bias = 0.0
        grip = float(env.grip()[0])
        gain = 0.5 if steer_gain is None else steer_gain(grip)
        if dodge in ("plain", "half"):
            local = torch.from_numpy(trace @ old_frame.T)
            bias = gain * float(port.turn(local, dodge if dodge == "half" else None)[1])
        if steer_pulse is not None:
            bias += steer_pulse(tick, gain)
        cmd = float(np.clip(cmd + bias, -1, 1))
        feel = obstacle.feelers(env, world)
        muted = copy(ctrl)
        muted_feel = feel.copy()
        muted_feel[0] = 0.0
        muted_action = muted.act(leg, body, cmd, muted_feel)
        old_phase = float(ctrl.phi[0])
        act = ctrl.act(leg, body, cmd, feel)
        old_hip = env.pos + env.hip[0] @ old_frame
        old_foot = env.feet()[0].copy()
        tangent = np.array([np.cos(env.a[0]), -env.side[0] * np.sin(env.a[0])])
        leg, body, _ = env.step(act)
        relative_foot_motion = env.feet()[0] - old_foot

        touch = np.zeros(2)
        depth = 0.0
        if len(world):
            offset = env.pos - world[0, :2]
            distance = np.linalg.norm(offset)
            radius = world[0, 2] + obstacle.RB
            depth = max(0.0, radius - distance)
            if depth:
                normal = offset / max(distance, 1e-9)
                env.pos = world[0, :2] + radius * normal
                touch = -normal @ old_frame.T * min(depth / 0.05, 1.0)

        if dodge is not None:
            trace = 0.85 * trace + 0.15 * (touch @ old_frame)
        travel = (env.pos + env.hip[0] @ rotation(env.th) - old_hip) @ old_frame.T
        swing_delta = float(act[0, 0] - muted_action[0, 0])
        data.append(dict(
            ray=float(feel[0]), grip=grip, phase=old_phase,
            swing=float(act[0, 0]), lift=float(act[0, 1]),
            reflex_swing=swing_delta, reflex_lift=float(act[0, 1] - muted_action[0, 1]),
            reflex_phase=float(ctrl.phi[0] - muted.phi[0]),
            contact_depth=float(depth), position=env.pos.tolist(), heading=float(env.th),
            relative_foot_motion=relative_foot_motion.tolist(), hip_motion=travel.tolist(),
            arrows=dict(touch=(0.25 * touch).tolist(),
                        reflex=(-0.25 * grip * swing_delta * tangent).tolist(),
                        actuation=(-0.25 * grip * act[0, 0] * tangent).tolist(),
                        motion=(0.25 * grip * travel / (crawl.DT * crawl.VA * crawl.LEG)).tolist()),
        ))
        if dodge is not None:
            data[-1].update(steer_bias=bias, inward_lateral=float(touch[1]))
    return dict(variant=variant, angle=angle, phase_offset_index=phase, body_seed=seed, ticks=data)


def inputs(rows):
    t = torch.zeros(TICKS + 30, len(rows), len(LANES), 2)
    for i, row in enumerate(rows):
        for lane in ("touch", "reflex", "actuation", "motion"):
            t[:TICKS, i, LANES.index(lane)] = torch.tensor([q["arrows"][lane] for q in row["ticks"]])
    touch, act, motion = (t[:, :, LANES.index(lane)] for lane in ("touch", "actuation", "motion"))
    t[:, :, LANES.index("plain")] = touch + act + motion
    seamed = touch + act + port.turn(motion, "half")
    t[:, :, LANES.index("half")] = seamed
    t[:, :, LANES.index("half_return")] = seamed
    equal = torch.zeros_like(act)
    equal[40:100, :, 0] = 0.30
    t[:, :, LANES.index("equal_plain")] = equal + equal
    t[:, :, LANES.index("equal_half")] = equal + port.turn(equal, "half")
    return t


def replay(stimulus, part, scale):
    quarter = torch.tensor([0.0, 1.0])
    t = torch.stack((stimulus, port.turn(stimulus, quarter)), dim=1)
    st = density.DenseStrip([None] + [part] * 4, scale, True, np.random.default_rng(843))
    h = st.zeros(t[0].numel() // 2)
    last = torch.zeros_like(t[0])
    traces = []
    for fields in t:
        join = fields.clone()
        loop = LANES.index("half_return")
        join[..., loop, :] += 0.65 * last[..., loop, :]
        h, arrows = st.step(h, join.clamp(-1, 1).reshape(-1, 1, 2))
        arrows = arrows.reshape(*join.shape[:-1], 5, 2)
        last = arrows[..., -1, :]
        traces.append(arrows[..., 1:, :].mean(dim=-2))
    return torch.stack(traces)


def rms(x):
    return float(x.square().sum(dim=-1).mean().sqrt())


def summarize(row, trace):
    raw = trace.clone()
    trace = trace - trace[..., :1, :]
    lane = lambda name: trace[..., LANES.index(name), :]
    act = torch.tensor([t["arrows"]["actuation"] for t in row["ticks"]])
    motion = torch.tensor([t["arrows"]["motion"] for t in row["ticks"]])
    mask = ((act * motion).sum(-1) > 0) & (act.norm(dim=-1) >= 0.02) & (motion.norm(dim=-1) >= 0.02)
    indices = mask.nonzero().flatten().tolist()
    indices = [i for i in indices if 20 <= i < TICKS - 4]
    delta = lane("plain")[:, 0].norm(dim=-1) - lane("half")[:, 0].norm(dim=-1)
    reduction = [float(delta[i + 4:min(i + 13, TICKS)].mean()) for i in indices]
    residual = {}
    for key in ("plain", "half"):
        y = lane(key)
        residual[key] = rms(y[:, 1] - port.turn(y[:, 0], torch.tensor([0., 1.])))
    return dict(
        equal_cancel=rms(lane("equal_half")[45:100]), equal_reinforce=rms(lane("equal_plain")[60:100]),
        rotation_rms=residual, aligned_ticks=len(indices), paired_reduction=reduction,
        drive=rms(lane("half_return")[TICKS - 10:TICKS, 0]),
        tail_return=rms(lane("half_return")[TICKS + 10:TICKS + 20, 0]),
        tail_open=rms(lane("half")[TICKS + 10:TICKS + 20, 0]),
        traces=np.round(raw[:, 0].numpy(), 6).tolist(),
    )


@torch.no_grad()
def main():
    if obstacle.FEEL != "ray":
        raise SystemExit("Use FEEL=ray to match the frozen controllers")
    density.KEEP_HEAR = False
    rows = [record(variant, angle, phase)
            for variant, angle, phase in product((1, 2, 3), ANGLES, range(4))]
    drive = inputs(rows)
    part = lib.load("relay_avg_s2")
    for scale in DENSITIES:
        traces = replay(drive, part, scale)
        for i, row in enumerate(rows):
            row.setdefault("replays", {})[str(scale)] = summarize(row, traces[:, :, i])
        print(f"{scale}x: {len(rows)} matched recordings", flush=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    path = HERE / "results" / f"reflex_seam_{stamp}.json"
    with path.open("x", encoding="utf-8") as file:
        json.dump(dict(dt=crawl.DT, lanes=LANES, rows=rows), file,
                  allow_nan=False, separators=(",", ":"))
        file.write("\n")
    print(path, flush=True)


if __name__ == "__main__":
    main()
