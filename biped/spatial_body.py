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
    def __init__(self, *, morphology='foundation', terrain=None, growth=None, stance=1.0, toddler_touch=False):
        if terrain is not None and morphology != 'human':
            raise ValueError('terrain fixtures require the human morphology')
        if morphology == 'foundation':
            self.model = mujoco.MjModel.from_xml_string(xml())
        elif morphology == 'toddler':
            if growth is not None or stance != 1.0:
                raise ValueError('the fixed kneeling toddler has no growth or stance parameters')
            if __package__:
                from .toddler_body import FALL_HEIGHT_FRACTION, toddler_xml
            else:
                from toddler_body import FALL_HEIGHT_FRACTION, toddler_xml
            if toddler_touch:
                if __package__:
                    from .toddler_touch import touch_xml as toddler_xml
                else:
                    from toddler_touch import touch_xml as toddler_xml
            self.model = mujoco.MjModel.from_xml_string(toddler_xml())
            self.hands = {side: int(self.model.body(side + '_hand').geomadr[0])
                          for side in ('right', 'left')}
        elif morphology == 'human':
            path = Path(__file__).with_name('human_spatial.xml')
            if growth is not None or stance != 1.0:
                if terrain is not None:
                    raise ValueError('terrain fixtures use the adult human only')
                try:
                    from .growth import grown_xml
                except ImportError:
                    from growth import grown_xml
                self.model = mujoco.MjModel.from_xml_string(
                    grown_xml(1.0 if growth is None else growth, stance))
            elif terrain is None:
                self.model = mujoco.MjModel.from_xml_path(str(path))
            else:
                self.model = mujoco.MjModel.from_xml_string(terrain.model_xml(path))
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
        self.ground_geoms = {self.floor}
        if terrain is not None:
            self.ground_geoms.update(i for i in range(self.model.ngeom)
                                     if self.model.geom(i).name.startswith('terrain_'))
        self.feet = {s: mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_GEOM, s + '_sole') for s in ('right', 'left')}
        self.vestibular_sensors = {name: mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_SENSOR, 'vestibular_' + name) for name in ('gyro', 'accel')}
        mujoco.mj_forward(self.model, self.data)
        # Fall line: the adult's .55 m pelvis height, scaled with a grown body.
        z0 = float(self.data.xpos[mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_BODY, 'pelvis'), 2])
        self.fall_z = .55 if (growth is None and stance == 1.0) else .55 * z0 / .9275

        if morphology == 'toddler':
            self.fall_z = FALL_HEIGHT_FRACTION * z0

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

    def contacts(self):
        touched = set()
        for contact in self.data.contact:
            if contact.geom1 in self.ground_geoms:
                touched.add(contact.geom2)
            if contact.geom2 in self.ground_geoms:
                touched.add(contact.geom1)
        return {side: geom in touched for side, geom in self.feet.items()}

    def fallen(self):
        pelvis = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_BODY, 'pelvis')
        up = self.data.xmat[pelvis].reshape(3, 3)[2, 2]
        return bool(self.data.xpos[pelvis, 2] < self.fall_z or up < np.cos(1.0))

    def step(self):
        mujoco.mj_step(self.model, self.data)
