"""Pandora experiment adapter. Run via python -m pandora hive biped/toddler_hive.py."""
import json
import numpy as np
import mujoco as mj

from .toddler_nursery import nursery

OBJECTIVES = {
    "travel": "Forward progress in metres of the slower foot while carrying weight. Aim to walk.",
    "explore": "Vertical range in metres of the less active foot. Aim to explore motion.",
}
WIDTH = 8
DT = .04


def episode(m, weights, seed, seconds, mode="live"):
    """Local observations in, bounded torques and cell division logits out."""
    d = mj.MjData(m)
    rng = np.random.default_rng(seed)
    n = m.nbody-1
    joints = m.actuator_trnid[:, 0]
    segment = m.jnt_bodyid[joints]-1
    slot = joints-m.body_jntadr[segment+1]
    foot = np.array([m.geom(side+"_sole").id for side in ("right", "left")])
    leg = m.geom_bodyid[foot]-1
    ids = np.arange(n)
    state = np.zeros((n, WIDTH))
    adjacent = m.body_parentid[1:, None] == np.arange(1, n+1)
    links = (adjacent | adjacent.T).astype(float)
    links /= links.sum(axis=1, keepdims=True)
    inputs = np.zeros((n, 8))
    pressure = np.zeros(n)
    force = np.zeros(6)
    births, trace = [], []
    for tick in range(round(seconds/DT)):
        mj.mj_forward(m, d)
        pressure.fill(0)
        for k, contact in enumerate(d.contact):
            mj.mj_contactForce(m, d, k, force)
            for body in m.geom_bodyid[contact.geom]:
                if body:
                    pressure[body-1] += force[0]
        inputs[segment, slot] = d.qpos[m.jnt_qposadr[joints]]
        inputs[segment, 3+slot] = d.qvel[m.jnt_dofadr[joints]]/5
        inputs[:, 6] = pressure/30
        inputs[:, 7] = rng.normal(size=n)
        # Shared recurrent weights. Segment means include all local daughters.
        count = np.bincount(ids, minlength=n)
        local = np.zeros((n, WIDTH))
        np.add.at(local, ids, state)
        local /= count[:, None]
        features = np.column_stack((np.tanh(inputs[ids]), state, local[ids], (links@local)[ids]))
        state = np.tanh(features @ weights["cell"])
        output = state[:n] @ weights["emit"]
        action = .34*np.tanh(output[segment, slot])
        d.ctrl[:] = 0 if mode == "silent" else action*m.actuator_ctrlrange[:, 1]
        # At each growth opportunity the network chooses divide or wait per segment.
        if tick % 10 == 9 and mode != "fixed":
            new = np.flatnonzero((output[:, 3] > output[:, 4]) & (count < 12))
            ids = np.r_[ids, new]
            state = np.vstack((state, np.zeros((len(new), WIDTH))))
            births.extend([tick, int(i)] for i in new)
        trace.append([*d.geom_xpos[foot, 0], *d.geom_xpos[foot, 2],
                      *pressure[leg], d.qpos[0], float(np.linalg.norm(d.ctrl)), len(ids)])
        mj.mj_step(m, d, nstep=round(DT/m.opt.timestep))
        if abs(d.time-(tick+1)*DT) > 1e-6 or not np.isfinite(d.qpos).all():
            raise ArithmeticError("Interrupted simulation")
    rows = np.array(trace)
    loaded = rows[:, 4:6] > 10
    last = [np.flatnonzero(column)[-1] for column in loaded.T]
    advance = rows[last, [0, 1]]-rows[0, :2]
    reach = np.ptp(rows[:, 2:4], axis=0)
    return dict(travel=float(min(advance)), explore=float(min(reach)),
                advance=advance.tolist(), range_m=reach.tolist(), cells=len(ids),
                pelvis_x=float(d.qpos[0]), loaded=loaded.mean(axis=0).tolist(),
                births=births, trace=rows.tolist())


def experiment(objective, out):
    if objective not in OBJECTIVES:
        raise ValueError("No matching objective")
    m, _ = nursery(500)
    rng = np.random.default_rng(2026)
    initial = dict(cell=rng.normal(0, .35, (32, WIDTH)), emit=rng.normal(0, .5, (WIDTH, 5)))
    best, high, scores = initial, -np.inf, []
    for i in range(32):
        candidate = initial if i == 0 else {
            k: v+rng.normal(0, .13, v.shape) for k, v in best.items()}
        score = episode(m, candidate, 5, 3)[objective]
        scores.append(score)
        if score > high:
            best, high = candidate, score
    np.savez(out/"cells.npz", **best)
    with np.load(out/"cells.npz", allow_pickle=False) as stored:
        frozen = dict(stored)
    trials = {}
    report = {}
    for seed in (11, 29, 47):
        trials[seed] = {}
        for mode in ("initial", "live", "fixed", "silent"):
            trials[seed][mode] = episode(m, initial if mode == "initial" else frozen, seed, 8, mode)
        report[seed] = {key: round(value[objective], 5) for key, value in trials[seed].items()}
        report[seed]["cells"] = trials[seed]["live"]["cells"]
        print(seed, report[seed], flush=True)
    with (out/"trials.json").open("x") as f:
        json.dump(dict(scores=scores, trials=trials, mujoco=mj.__version__, dt=DT,
                       columns="right_x left_x right_z left_z right_N left_N pelvis_x torque_norm cells"),
                  f, allow_nan=False)
    return dict(objective=objective, metric=OBJECTIVES[objective], results=report,
                controls="initial unfitted, live fitted, fixed fitted without births, silent motor cut",
                limits="Spring harness. Foot movement may be sliding. Scores do not prove walking.")

