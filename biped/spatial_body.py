"""Spatial biped foundation: named 3-D joints and local actuator interface.

This is independent of the legacy planar world and its positional indices.
Joint targets are a hand-written diagnostic, not a trained walking controller.
"""
from pathlib import Path

import numpy as np
import mujoco

AXES = {'pitch': '0 1 0', 'roll': '1 0 0', 'yaw': '0 0 1'}
JOINTS = ([f'spine_{level}_{axis}' for level in ('lower', 'upper') for axis in AXES] +
          [f'{side}_hip_{axis}' for side in ('right', 'left') for axis in AXES] +
          [f'{side}_{joint}' for side in ('right', 'left') for joint in ('knee', 'ankle_pitch', 'ankle_roll')])


def hinges(prefix, axes, limit, damping):
    return ''.join(f'<joint name="{prefix}_{a}" type="hinge" axis="{AXES[a]}" range="-{limit} {limit}" damping="{damping}" armature="0.05"/>' for a in axes)


def leg(side, y):
    return f'''<body name="{side}_thigh" pos="0 {y} -0.05">
      {hinges(side + '_hip', AXES, 50, 2)}
      <geom name="{side}_thigh_geom" type="capsule" fromto="0 0 0 0 0 -0.43" size="0.055" mass="7"/>
      <body name="{side}_shin" pos="0 0 -0.43">
        <joint name="{side}_knee" type="hinge" axis="0 1 0" range="-120 10" damping="2" armature="0.05"/>
        <geom type="capsule" fromto="0 0 0 0 0 -0.43" size="0.045" mass="3.3"/>
        <body name="{side}_foot" pos="0 0 -0.43">
          {hinges(side + '_ankle', ('pitch', 'roll'), 35, 1)}
          <geom name="{side}_sole" type="box" pos="0.06 0 -0.025" size="0.14 0.055 0.025" mass="1" contype="1" conaffinity="1" friction="1.2 0.01 0.001"/>
        </body>
      </body>
    </body>'''


def xml():
    actuators = ''.join(f'<motor name="drive_{j}" joint="{j}" gear="1" ctrllimited="true" ctrlrange="-120 120"/>' for j in JOINTS)
    return f'''<mujoco model="spatial_biped"><compiler angle="degree"/><option timestep="0.002" integrator="implicitfast"/>
      <default><geom contype="0" conaffinity="0"/></default><worldbody>
      <geom name="floor" type="plane" size="20 20 .1" contype="1" conaffinity="1"/>
      <body name="pelvis" pos="0 0 0.96"><freejoint name="root"/>
        <geom type="box" size=".12 .14 .07" mass="12"/>
        {leg('right', '-0.10')}{leg('left', '0.10')}
        <body name="abdomen" pos="0 0 .07">{hinges('spine_lower', AXES, 30, 4)}
          <geom type="capsule" fromto="0 0 0 0 0 .18" size=".11" mass="12"/>
          <body name="chest" pos="0 0 .18">{hinges('spine_upper', AXES, 25, 4)}
            <geom type="capsule" fromto="0 0 0 0 0 .25" size=".13" mass="15"/>
            <body name="head" pos="0 0 .36"><geom type="sphere" size=".10" mass="5"/><site name="vestibule" size=".005"/></body>
          </body>
        </body>
      </body></worldbody><actuator>{actuators}</actuator>
      <sensor><gyro name="vestibular_gyro" site="vestibule"/><accelerometer name="vestibular_accel" site="vestibule"/></sensor></mujoco>'''


class SpatialBody:
    def __init__(self, *, morphology='foundation'):
        self.fall_height = .55
        if morphology == 'foundation':
            self.model = mujoco.MjModel.from_xml_string(xml())
        elif morphology == 'human':
            path = Path(__file__).with_name('human_spatial.xml')
            self.model = mujoco.MjModel.from_xml_path(str(path))
        elif morphology == 'toddler':
            if __package__:
                from .toddler_body import FALL_HEIGHT_FRACTION, toddler_xml
            else:
                from toddler_body import FALL_HEIGHT_FRACTION, toddler_xml

            self.model = mujoco.MjModel.from_xml_string(toddler_xml())
            root = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_JOINT, 'root')
            self.fall_height = FALL_HEIGHT_FRACTION * self.model.qpos0[self.model.jnt_qposadr[root] + 2]
        else:
            raise ValueError(f'unknown spatial morphology: {morphology!r}')
        self.data = mujoco.MjData(self.model)
        self.joints = {}
        self.actuators = {}
        for actuator in range(self.model.nu):
            joint = int(self.model.actuator_trnid[actuator, 0])
            name = mujoco.mj_id2name(self.model, mujoco.mjtObj.mjOBJ_JOINT, joint)
            self.joints[name] = joint
            self.actuators[name] = actuator
        self.floor = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_GEOM, 'floor')
        self.feet = {s: mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_GEOM, s + '_sole') for s in ('right', 'left')}
        self.hands = {}
        for side in ('right', 'left'):
            hand = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_BODY, side + '_hand')
            if hand >= 0:
                self.hands[side] = int(self.model.body_geomadr[hand])
        self.vestibular_sensors = {name: mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_SENSOR, 'vestibular_' + name) for name in ('gyro', 'accel')}
        mujoco.mj_forward(self.model, self.data)

    def vestibular(self):
        """Head-frame angular velocity (rad/s) and specific force (m/s²)."""
        return {name: self.data.sensordata[self.model.sensor_adr[idx]:self.model.sensor_adr[idx] + 3].copy()
                for name, idx in self.vestibular_sensors.items()}

    def angles(self):
        return {n: float(self.data.qpos[self.model.jnt_qposadr[j]]) for n, j in self.joints.items()}

    def velocities(self):
        return {n: float(self.data.qvel[self.model.jnt_dofadr[j]]) for n, j in self.joints.items()}

    def drive(self, torque):
        unknown = set(torque) - self.actuators.keys()
        if unknown: raise ValueError(f'unknown joints: {sorted(unknown)}')
        self.data.ctrl[:] = 0
        for name, value in torque.items(): self.data.ctrl[self.actuators[name]] = value

    def actuator_feedback(self, targets=None):
        """Ideal diagnostic scaffold, sampled from the current MuJoCo state.

        External load is generalized applied + constraint torque, not a
        complete measurement of gravity, passive or inertial resistance.
        Position targets, when provided, are explicit controller intentions.
        """
        targets = {} if targets is None else targets
        unknown = set(targets) - self.joints.keys()
        if unknown: raise ValueError(f'unknown targets: {sorted(unknown)}')
        out = {}
        for name, joint in self.joints.items():
            dof = self.model.jnt_dofadr[joint]
            actuator = self.actuators[name]
            command = float(self.data.ctrl[actuator])
            load = float(self.data.qfrc_applied[dof] + self.data.qfrc_constraint[dof])
            angle = float(self.data.qpos[self.model.jnt_qposadr[joint]])
            target = targets.get(name)
            out[name] = dict(command=command, actuator_force=float(self.data.actuator_force[actuator]),
                             angle=angle, velocity=float(self.data.qvel[dof]), signed_load=load,
                             opposition=max(0., -np.sign(command) * load) if command else None,
                             target=None if target is None else float(target),
                             position_error=None if target is None else float(target) - angle)
        return out

    def contacts(self):
        return self._floor_contacts(self.feet)

    def hand_contacts(self):
        """Left/right hand geometry touching the floor, for models with hands."""
        return self._floor_contacts(self.hands)

    def _floor_contacts(self, geoms):
        pairs = [{self.data.contact[i].geom1, self.data.contact[i].geom2} for i in range(self.data.ncon)]
        return {side: {self.floor, geom} in pairs for side, geom in geoms.items()}

    def fallen(self):
        pelvis = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_BODY, 'pelvis')
        up = self.data.xmat[pelvis].reshape(3, 3)[2, 2]
        return bool(self.data.xpos[pelvis, 2] < self.fall_height or up < np.cos(1.0))

    def step(self):
        mujoco.mj_step(self.model, self.data)
