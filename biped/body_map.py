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


class BodyMap:
    def __init__(self, seed=1, density=1., placement=0):
        part = FP.load(f'frelay_L1H3_s{seed}')
        # Batch axis is independent volume state; no connections between channels.
        self.strip = FP.CloudStrip([None, part, None], density, np.random.default_rng(placement))
        self.h = self.strip.zeros(len(CHANNELS))

    @torch.no_grad()
    def step(self, joint_angles, vestibular):
        raw = np.array([joint_angles[name] for name in JOINTS] + list(vestibular['gyro']) + list(vestibular['accel']), dtype=np.float32)
        scaled = np.clip(raw / SCALES, -.8, .8)
        fields = torch.zeros(len(CHANNELS), 2, 2)
        fields[:, 0, 0] = torch.from_numpy(scaled)
        self.h, arrows = self.strip.step(self.h, fields)
        output = arrows[:, 1, 0].cpu().numpy().copy()
        return dict(zip(CHANNELS, output.tolist()))
