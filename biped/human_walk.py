"""First-lift diagnostic on the articulated human, behind the gait ports."""
from dataclasses import dataclass
from math import isfinite

import mujoco
import numpy as np


@dataclass(frozen=True)
class TerrainSample:
    forward_m: float
    left_m: float
    height_m: float
    valid: bool


@dataclass(frozen=True)
class TerrainObservation:
    """Samples in the horizontal pelvis-origin, body-heading frame."""

    samples: tuple[TerrainSample, ...]


def other(side):
    return 'left' if side == 'right' else 'right'


def diagnostic_sole_loads(body):
    """Compressive contact-normal force (N) per sole, summed over its patches.

    This solver-backed proxy is the reference for a local pressure sensor.
    Contact-normal force coincides with vertical load on level ground.
    """
    sides = {geom: side for side, geom in body.feet.items()}
    loads = dict.fromkeys(body.feet, 0.0)
    wrench = np.empty(6)
    for i, contact in enumerate(body.data.contact[:body.data.ncon]):
        if contact.efc_address < 0:
            continue
        for geom in (contact.geom1, contact.geom2):
            if geom in sides:
                mujoco.mj_contactForce(body.model, body.data, i, wrench)
                loads[sides[geom]] += max(0.0, float(wrench[0]))
    return loads


class LiftUrge:
    """Handwritten reaction-port reference, with matched cue ablations."""

    def __init__(self, mode='sustained'):
        if mode not in ('touch', 'instant', 'sustained', 'neutral'):
            raise ValueError(f'unknown reaction mode: {mode}')
        self.mode = mode
        self.reset()

    def reset(self):
        self.held_s = 0.0

    def update(self, advance_mps, support_touch, support_bw, swing_bw, dt):
        loaded = (support_bw is not None and swing_bw is not None
                  and isfinite(support_bw) and isfinite(swing_bw)
                  and support_bw >= 0.75 and 0 <= swing_bw <= 0.20)
        enabled = advance_mps > 0
        self.held_s = self.held_s + dt if enabled and loaded else 0.0
        if not enabled or self.mode == 'neutral':
            return 0.0
        if self.mode == 'touch':
            return float(support_touch)
        if self.mode == 'instant':
            return float(loaded)
        return float(self.held_s >= 0.060 - 1e-12)


class HumanWalkPolicy:
    """Resettable diagnostic policy with one unilateral lift per episode."""

    def __init__(self, *, lift_side='right', reaction='sustained'):
        if lift_side not in ('right', 'left'):
            raise ValueError(f'unknown lift side: {lift_side}')
        self.lift_side = lift_side
        self.reaction = LiftUrge(reaction)
        self.reset()

    def reset(self):
        self.reaction.reset()
        self.elapsed_s = 0.0
        self.lift_started_s = None
        self.lift_urge = 0.0

    def __call__(self, body, desired_forward_speed_mps, desired_heading_rad,
                 terrain: TerrainObservation | None = None):
        dt = body.model.opt.timestep
        weight = body.model.body_mass.sum() * np.linalg.norm(body.model.opt.gravity)
        side = self.lift_side
        opposite = other(side)
        transferring = self.elapsed_s >= 0.20 - 1e-12 and desired_forward_speed_mps > 0
        advance = desired_forward_speed_mps if transferring else 0.0
        loads = diagnostic_sole_loads(body)
        self.lift_urge = self.reaction.update(
            advance, body.contacts()[opposite], loads[opposite] / weight, loads[side] / weight, dt)
        if self.lift_urge and self.lift_started_s is None:
            self.lift_started_s = self.elapsed_s

        targets = dict.fromkeys(body.joints, 0.0)
        if (self.lift_started_s is not None
                and self.elapsed_s - self.lift_started_s < 0.100 - 1e-12):
            targets[f'{side}_hip_pitch'] = 0.18
            targets[f'{side}_knee'] = -0.36
            targets[f'{side}_ankle_pitch'] = 0.18

        angles, rates = body.angles(), body.velocities()
        torque = {}
        for joint in targets:
            leg = any(part in joint for part in ('_ankle_', '_hip_', '_knee'))
            k, d = (220, 16) if leg else (65, 6)
            torque[joint] = k * (targets[joint] - angles[joint]) - d * rates[joint]

        # A small mirrored roll moment through the soles asks the body to
        # transfer weight. It supplies joint torque only.
        if transferring:
            torque[f'{side}_ankle_roll'] -= 12.0
            torque[f'{opposite}_ankle_roll'] += 12.0

        self.elapsed_s += dt
        return torque
