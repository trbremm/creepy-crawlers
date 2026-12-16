"""Matched generalized-load and body-map scaffold checks for every joint."""
import json
from pathlib import Path
import numpy as np
import mujoco
from spatial_body import SpatialBody, JOINTS
from body_map import BodyMap


def opposition(command, load):
    return max(0., -np.sign(command) * load) if command else None


def episode(joint, sign, seed, condition):
    body = SpatialBody()
    body.model.opt.gravity[:] = 0
    body.model.geom_contype[:] = 0
    body.model.geom_conaffinity[:] = 0
    rng = np.random.default_rng(seed)
    body.data.qvel[:] = rng.normal(0, .002, body.model.nv)
    jid = body.joints[joint]; dof = body.model.jnt_dofadr[jid]
    body.drive({joint: 12. * sign})
    applied = {'free': 0., 'opposed': -8. * sign, 'assisted': 8. * sign}[condition]
    body.data.qfrc_applied[dof] = applied
    mujoco.mj_forward(body.model, body.data)
    start = body.actuator_feedback({joint: sign * .3})[joint]
    for _ in range(50): body.step()
    mujoco.mj_forward(body.model, body.data)
    end = body.actuator_feedback({joint: sign * .3})[joint]
    return dict(joint=joint, sign=sign, seed=seed, condition=condition,
                start=start, end=end, signed_travel=sign * (end['angle'] - start['angle']))


def main():
    rows = [episode(j, s, seed, mode) for j in JOINTS for s in (-1, 1)
            for seed in (11, 29, 47) for mode in ('free', 'opposed', 'assisted')]
    triples = [rows[i:i+3] for i in range(0, len(rows), 3)]
    for free, opposed, assisted in triples:
        assert abs(free['start']['signed_load']) < 1e-8
        assert abs(opposed['start']['opposition'] - 8) < 1e-8
        assert abs(assisted['start']['opposition']) < 1e-8
    # One seam reverses both signed coordinates; two restore them.
    seam = lambda x: (-x[0], -x[1])
    seam_rows = []
    for s in (-1, 1):
        original = (12. * s, -8. * s)
        paths = [original, seam(original), seam(seam(original))]
        scores = [opposition(*x) for x in paths]
        assert scores == [8., 8., 8.]
        seam_rows.append(dict(input=original, paths=paths, opposition=scores))
    zero = SpatialBody().actuator_feedback()
    assert all(v['opposition'] is None for v in zero.values())
    mapper = BodyMap(1, 1., 71, include_joint_velocity=True, include_joint_load=True)
    angles = {n: 0. for n in JOINTS}; rates = dict(angles)
    # Replay measurements captured from the matching live opposed-load trials.
    loads = {n: next(r['start']['signed_load'] for r in rows
                     if r['joint'] == n and r['sign'] == (1 if i % 2 == 0 else -1)
                     and r['seed'] == 11 and r['condition'] == 'opposed')
             for i, n in enumerate(JOINTS)}
    vest = dict(gyro=[0., 0., 0.], accel=[0., 0., 0.])
    for _ in range(40):
        mapped = mapper.step(angles, vest, rates, loads)
    errors = [mapped[f'{n}_load'] - loads[n] / 120 for n in JOINTS]
    smaller = sum(o['signed_travel'] < f['signed_travel'] for f, o, a in triples)
    larger = sum(a['signed_travel'] > f['signed_travel'] for f, o, a in triples)
    out = dict(rows=rows, seams=seam_rows, zero_command_is_undefined=True,
               map=dict(seed=1, density=1, placement=71, ticks=40, rmse=float(np.sqrt(np.mean(np.square(errors)))),
                        signed_loads=loads, output={n: mapped[f'{n}_load'] for n in JOINTS}),
               smaller_opposed=smaller, larger_assisted=larger, comparisons=len(triples))
    path = Path(__file__).parent / 'results/resistance_probe_live_map_20261211.json'
    with path.open('x', encoding='utf-8') as f: json.dump(out, f, indent=1)
    print('triples', len(triples), 'opposed smaller', smaller, 'assisted larger', larger,
          'load-map RMSE', out['map']['rmse'], flush=True)


if __name__ == '__main__':
    main()
