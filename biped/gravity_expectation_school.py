"""Shared local gravity-load prediction and matched static contact screen.

This is a fixed-pose scalar scaffold, not a trained point-cloud volume.
"""
import json
from pathlib import Path
import mujoco
import numpy as np
import torch
from spatial_body import xml

torch.set_num_threads(1)
SIDES = ('right', 'left')
RNG_TRAIN, RNG_TEST = 72019, 92041


class World:
    def __init__(self):
        obstacles = ''.join(f'<body name="wallbody_{s}" mocap="true" pos="10 0 0"><geom name="wall_{s}" type="box" size=".04 .12 .10" contype="1" conaffinity="1"/></body>' for s in SIDES)
        model_xml = xml().replace('<freejoint name="root"/>', '').replace('<body name="pelvis"', obstacles + '<body name="pelvis"')
        self.m = mujoco.MjModel.from_xml_string(model_xml); self.d = mujoco.MjData(self.m)
        m = self.m
        self.pelvis = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, 'pelvis')
        self.feet = [mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_GEOM, s + '_sole') for s in SIDES]
        self.walls = [mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_GEOM, 'wall_' + s) for s in SIDES]
        self.mocap = [m.body_mocapid[mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, 'wallbody_' + s)] for s in SIDES]
        self.hips = [mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, s + '_hip_pitch') for s in SIDES]
        self.dofs = [m.jnt_dofadr[j] for j in self.hips]
        floor = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_GEOM, 'floor')
        m.geom_contype[floor] = m.geom_conaffinity[floor] = 0

    def sample(self, pitch, angles, gravity=9.81, obstacle=None):
        m, d = self.m, self.d
        mujoco.mj_resetData(m, d)
        m.body_quat[self.pelvis] = [np.cos(pitch / 2), 0, np.sin(pitch / 2), 0]
        m.opt.gravity[:] = [0, 0, -gravity]
        for i, j in enumerate(self.hips): d.qpos[m.jnt_qposadr[j]] = angles[i]
        for w in self.walls: m.geom_contype[w] = m.geom_conaffinity[w] = 0
        mujoco.mj_forward(m, d)
        # Bias is the generalized motor torque required to hold still without contact.
        d.ctrl[:] = [d.qfrc_bias[m.jnt_dofadr[m.actuator_trnid[a, 0]]] for a in range(m.nu)]
        features = []
        local_g = d.xmat[self.pelvis].reshape(3, 3).T @ m.opt.gravity / 9.81
        for q in angles:
            features.append([local_g[0]*np.cos(q), local_g[2]*np.sin(q),
                             local_g[0]*np.sin(q), local_g[2]*np.cos(q), 1.])
        if obstacle is not None:
            w, foot = self.walls[obstacle], self.feet[obstacle]
            d.mocap_pos[self.mocap[obstacle]] = d.geom_xpos[foot] + [0.16, 0, 0]
            m.geom_contype[w] = m.geom_conaffinity[w] = 1
            mujoco.mj_forward(m, d)
        gravity_torque = d.qfrc_bias[self.dofs].copy()
        contact_torque = d.qfrc_constraint[self.dofs].copy()
        touches = []
        force = np.zeros(6)
        for i in range(d.ncon):
            mujoco.mj_contactForce(m, d, i, force)
            touches.append(dict(geom1=int(d.contact[i].geom1), geom2=int(d.contact[i].geom2), normal=float(force[0])))
        return dict(features=features, bias=gravity_torque.tolist(), constraint=contact_torque.tolist(),
                    sensed=(gravity_torque - contact_torque).tolist(), touches=touches)


def poses(seed, count):
    r = np.random.default_rng(seed)
    return [(float(r.uniform(-.35, .35)), r.uniform(-.65, .65, 2).tolist()) for _ in range(count)]


def fit(features, target, seed):
    torch.manual_seed(seed)
    model = torch.nn.Linear(5, 1, bias=False)
    opt = torch.optim.Adam(model.parameters(), lr=.03)
    x = torch.tensor(features, dtype=torch.float32); y = torch.tensor(target, dtype=torch.float32).reshape(-1, 1) / 10
    for _ in range(1200):
        loss = ((model(x)-y)**2).mean()
        opt.zero_grad(); loss.backward(); opt.step()
    return model.weight.detach().numpy().reshape(-1)


def main():
    w = World(); train = [w.sample(p, q) for p, q in poses(RNG_TRAIN, 512)]
    X = np.array([s['features'] for s in train]).reshape(-1, 5)
    Y = np.array([s['bias'] for s in train]).reshape(-1)
    weights = [fit(X, Y, seed) for seed in (1, 2, 3)]
    out = []
    for index, (pitch, angles) in enumerate(poses(RNG_TEST, 128)):
        for cond, grav, side in [('normal', 9.81, None), ('right', 9.81, 0), ('left', 9.81, 1),
                                  ('gravity_low', 9.81*.7, None), ('gravity_high', 9.81*1.3, None)]:
            sample = w.sample(pitch, angles, grav, side)
            pred = [list((np.array(sample['features']) @ weight * 10)) for weight in weights]
            out.append(dict(index=index, condition=cond, pitch=pitch, angles=angles, gravity=grav,
                            prediction=pred, **sample))
    path = Path(__file__).parent / 'results/gravity_expectation_contact_20261211.json'
    with path.open('x', encoding='utf-8') as f: json.dump(dict(weights=[w.tolist() for w in weights], rows=out), f, indent=1)
    for seed in range(3):
        norm = [r for r in out if r['condition'] == 'normal']
        err = np.array([np.array(r['prediction'][seed])-r['bias'] for r in norm])
        print('seed', seed+1, 'normal rmse Nm', float(np.sqrt(np.mean(err**2))))
        for cond in ('normal','right','left','gravity_low','gravity_high'):
            rr = [r for r in out if r['condition']==cond]
            residual = np.array([np.array(r['sensed'])-r['prediction'][seed] for r in rr])
            print(cond, 'flagged', int((np.abs(residual)>3).any(1).sum()), 'contacts', sum(bool(r['touches']) for r in rr),
                  'side flags', (np.abs(residual)>3).sum(0).tolist())


if __name__ == '__main__':
    main()
