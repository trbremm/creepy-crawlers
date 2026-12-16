"""Body interface only. Pandora supplies development, sensing route and motor signals."""
import mujoco as mj
import numpy as np
from .toddler_nursery import nursery

OBJECTIVES = {
    "pressure": "Try local contact information first for supported weight transfer.",
    "motion": "Try joint movement information first for limb exploration.",
}
SOURCES = ("biped/toddler_genome.py", "biped/toddler_nursery.py",
           "biped/toddler_body.py", "biped/human_spatial.xml")


class Body:
    def __init__(self, seed):
        m, d = self.m, self.d = nursery(500)
        self.joints = m.actuator_trnid[:, 0]
        self.width = m.nu
        self.scale = m.actuator_ctrlrange[:, 1]*.34
        self.dofs = m.jnt_dofadr[self.joints]
        d.qvel[:] = np.random.default_rng(seed).normal(0, .005, m.nv)
        mj.mj_forward(m, d)

    def sense(self):
        m, d = self.m, self.d
        load = np.zeros(m.nbody)
        force = np.zeros(6)
        for k, contact in enumerate(d.contact):
            mj.mj_contactForce(m, d, k, force)
            load[m.geom_bodyid[contact.geom]] += force[0]
        return np.tanh(np.column_stack((load[m.jnt_bodyid[self.joints]]/30,
                                       d.qvel[self.dofs]/5))).tolist()

    def advance(self, drive):
        m, d = self.m, self.d
        d.ctrl[:] = self.scale*np.clip(drive, -1, 1)
        mj.mj_forward(m, d)
        delivered = d.actuator_force.copy()
        expected = d.ctrl.copy()
        if not np.allclose(delivered, expected, rtol=0, atol=1e-10):
            raise ValueError("Unexpected motor source")
        before = d.time
        mj.mj_step(m, d, nstep=round(.04/m.opt.timestep))
        mj.mj_forward(m, d)
        if abs(d.time-before-.04) > 1e-8 or not np.isfinite(d.qpos).all():
            raise ValueError("Interrupted physics")
        return delivered.tolist(), d.qpos.tolist()

