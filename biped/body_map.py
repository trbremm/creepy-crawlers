"""Named body-signal map stored in independent, pretrained relay volumes.

Sensor scaling and channel layout are explicit port plumbing. The state itself
is the neuron activity; this is not yet a geometric body schema or sensor fusion.
"""
import sys
from pathlib import Path
import numpy as np
import torch
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'library'))
import fieldpart as FP
from spatial_body import JOINTS

torch.set_num_threads(1)
CHANNELS = list(JOINTS) + [f'head_gyro_{a}' for a in 'xyz'] + [f'head_accel_{a}' for a in 'xyz']
SCALES = np.array([1.] * len(JOINTS) + [4.] * 3 + [20.] * 3, dtype=np.float32)
RATE_CHANNELS = [f'{name}_rate' for name in JOINTS]
LOAD_CHANNELS = [f'{name}_load' for name in JOINTS]


class BodyMap:
    def __init__(self, seed=1, density=1., placement=0, include_joint_velocity=False, include_joint_load=False):
        part = FP.load(f'frelay_L1H3_s{seed}')
        self.include_joint_velocity = include_joint_velocity
        self.include_joint_load = include_joint_load
        self.channels = CHANNELS + (RATE_CHANNELS if include_joint_velocity else []) + (LOAD_CHANNELS if include_joint_load else [])
        self.scales = np.concatenate([SCALES] + ([np.full(len(JOINTS), 4., dtype=np.float32)] if include_joint_velocity else []) +
                                     ([np.full(len(JOINTS), 120., dtype=np.float32)] if include_joint_load else []))
        # Batch axis is independent volume state; no connections between channels.
        self.strip = FP.CloudStrip([None, part, None], density, np.random.default_rng(placement))
        self.h = self.strip.zeros(len(self.channels))

    @torch.no_grad()
    def step(self, joint_angles, vestibular, joint_velocities=None, joint_loads=None):
        if self.include_joint_velocity and joint_velocities is None:
            raise ValueError('joint velocities are required when velocity channels are enabled')
        if self.include_joint_load and joint_loads is None:
            raise ValueError('joint loads are required when load channels are enabled')
        values = [joint_angles[name] for name in JOINTS] + list(vestibular['gyro']) + list(vestibular['accel'])
        if self.include_joint_velocity:
            values += [joint_velocities[name] for name in JOINTS]
        if self.include_joint_load:
            values += [joint_loads[name] for name in JOINTS]
        raw = np.array(values, dtype=np.float32)
        scaled = np.clip(raw / self.scales, -.8, .8)
        fields = torch.zeros(len(self.channels), 2, 2)
        fields[:, 0, 0] = torch.from_numpy(scaled)
        self.h, arrows = self.strip.step(self.h, fields)
        output = arrows[:, 1, 0].cpu().numpy().copy()
        return dict(zip(self.channels, output.tolist()))
