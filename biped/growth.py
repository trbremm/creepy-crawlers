"""Grow the spatial human from a toddler (g=0) to the adult (g=1) by design.

The adult is exactly `human_spatial.xml`. Every other stage rescales that
file segment by segment: lengths, widths, masses, joint damping, armature
and motor strength. Joint names, axes, signs and ranges never change, so any
controller written against the adult's named ports runs unchanged on every
stage. Only magnitudes move.

Toddler targets (about 18-24 months): 0.85 m and 12 kg; head about 18% of the
mass and a quarter of the height; legs about 44% of the height (adult 53%);
feet half as long; a wider pelvis relative to height. These are modelling
choices from general growth charts, not a fitted dataset.

Each factor grows geometrically, f(g) = f0 ** (1 - g), so equal steps in g are
equal growth ratios.

Strength follows muscle: maximal torque ~ cross-section x moment arm ~ size**3
with size = stature ratio. Damping and armature follow dynamic similarity
(M L**1.5 and M L**2), so passive joints feel the same in body units.
"""
from pathlib import Path
import xml.etree.ElementTree as ET

import numpy as np

ADULT = Path(__file__).with_name('human_spatial.xml')
ADULT_STATURE_M = 1.75
TODDLER_STATURE_M = 0.85

# Toddler factor relative to the adult segment: (x, y, z) length factors, mass factor.
# x forward, y lateral, z along the segment for limbs and trunk.
T0 = {
    'pelvis':    ((0.55, 0.62, 0.50), 5.4 / 34.79),
    'abdomen':   ((0.58, 0.62, 0.52), 5.4 / 34.79),
    'chest':     ((0.58, 0.62, 0.52), 5.4 / 34.79),
    'thigh':     ((0.55, 0.55, 0.40), 3.4 / 22.54),
    'shin':      ((0.55, 0.55, 0.40), 3.4 / 22.54),
    'foot':      ((0.50, 0.62, 0.50), 3.4 / 22.54),
    'upper_arm': ((0.55, 0.55, 0.45), 1.0 / 7.0),
    'forearm':   ((0.55, 0.55, 0.45), 1.0 / 7.0),
    'hand':      ((0.50, 0.50, 0.50), 1.0 / 7.0),
    'head':      ((0.74, 0.74, 0.74), 2.2 / 5.67),
}
NECK_IN_CHEST = 0.34    # adult chest origin to neck joint (m); the rest of head pos is the neck


def group(body_name):
    for key in ('upper_arm', 'forearm', 'hand', 'thigh', 'shin', 'foot'):
        if body_name.endswith(key):
            return key
    return body_name


def factors(name, g):
    (fx, fy, fz), fm = T0[name]
    p = 1.0 - g
    return np.array([fx, fy, fz]) ** p, fm ** p


def stature_ratio(g):
    return (TODDLER_STATURE_M / ADULT_STATURE_M) ** (1.0 - g)


def vec(text):
    return np.array([float(v) for v in text.split()])


def fmt(values):
    return ' '.join(f'{v:.6g}' for v in values)


def grown_xml(g=1.0, stance=1.0):
    """Return the MJCF text of growth stage g (0 toddler .. 1 adult).

    stance multiplies the lateral hip offset on top of growth (1 = designed).
    """
    if not 0.0 <= g <= 1.0:
        raise ValueError('g must lie in [0, 1]')
    tree = ET.parse(ADULT)
    root = tree.getroot()
    if g == 1.0 and stance == 1.0:
        return ET.tostring(root, encoding='unicode')
    s = stature_ratio(g)
    total_mass_ratio = []

    def walk(body, parent):
        name = group(body.get('name'))
        f, fm = factors(name, g)
        pos = vec(body.get('pos', '0 0 0'))
        if parent is None:
            pass  # pelvis height set after the legs are known
        elif name == 'head':
            fc, _ = factors('chest', g)
            neck = pos[2] - NECK_IN_CHEST
            pos = np.array([0, 0, NECK_IN_CHEST * fc[2] + neck * f[2]])
        else:
            fp, _ = factors(parent, g)
            pos = pos * fp
            if name == 'thigh':
                pos[1] *= stance
        body.set('pos', fmt(pos))
        for joint in body.findall('joint'):
            if joint.get('pos'):
                joint.set('pos', fmt(vec(joint.get('pos')) * f))
        for geom in body.findall('geom'):
            if geom.get('pos'):
                geom.set('pos', fmt(vec(geom.get('pos')) * f))
            if geom.get('fromto'):
                geom.set('fromto', fmt(vec(geom.get('fromto')) * np.tile(f, 2)))
            size = vec(geom.get('size'))
            kind = geom.get('type')
            if kind in ('box', 'ellipsoid'):
                size = size * f
            elif kind == 'capsule':
                size = size * f[0]
            elif kind == 'sphere':
                size = size * f.min()
            geom.set('size', fmt(size))
            mass = float(geom.get('mass')) * fm
            geom.set('mass', f'{mass:.6g}')
            total_mass_ratio.append(mass)
        for site in body.findall('site'):
            if site.get('pos'):
                site.set('pos', fmt(vec(site.get('pos')) * f))
        for child in body.findall('body'):
            walk(child, name)

    world = root.find('worldbody')
    pelvis = world.find('body')
    walk(pelvis, None)
    mass_ratio = sum(total_mass_ratio) / 70.0

    # Passive joint terms and motor strength in body units.
    for joint in root.iter('joint'):
        if joint.get('damping'):
            joint.set('damping', f'{float(joint.get("damping")) * mass_ratio * s ** 1.5:.6g}')
        if joint.get('armature'):
            joint.set('armature', f'{float(joint.get("armature")) * mass_ratio * s ** 2:.6g}')
    for motor in root.iter('motor'):
        lo, hi = vec(motor.get('ctrlrange'))
        motor.set('ctrlrange', fmt([lo * s ** 3, hi * s ** 3]))

    # Stand the pelvis so the soles just touch, like the adult file.
    ft, _ = factors('thigh', g)
    fs, _ = factors('shin', g)
    ff, _ = factors('foot', g)
    hip = .42875 * ft[2] + .4305 * fs[2] + (.03925 + .03) * ff[2] - .001
    pelvis.set('pos', fmt([0, 0, hip]))
    return ET.tostring(root, encoding='unicode')


def body_units(model):
    """Weight (N), hip height (m) and pendulum time (s) of a compiled stage."""
    import mujoco
    data = mujoco.MjData(model)
    mujoco.mj_forward(model, data)
    weight = float(model.body_mass.sum() * np.linalg.norm(model.opt.gravity))
    hip = float(data.xpos[model.body('pelvis').id, 2])
    return {'weight_n': weight, 'mass_kg': weight / np.linalg.norm(model.opt.gravity),
            'hip_m': hip, 'time_s': float(np.sqrt(hip / np.linalg.norm(model.opt.gravity)))}


def load_stiffness(model):
    """Gravity stiffness each joint must beat in the neutral pose (N m / rad).

    Leg joints carry half of everything above them (two-legged stance).
    Trunk, neck and arm joints carry their own subtree about the joint axis.
    This is the designed growth rule for servo gains: a gain written as a
    multiple of the load a joint holds stays right while proportions change.
    """
    import mujoco
    data = mujoco.MjData(model)
    mujoco.mj_forward(model, data)
    g = float(np.linalg.norm(model.opt.gravity))
    total = float(model.body_mass.sum())
    com = data.subtree_com[0]
    out = {}
    for j in range(model.njnt):
        name = model.joint(j).name
        if model.jnt_type[j] != mujoco.mjtJoint.mjJNT_HINGE:
            continue
        anchor = data.xanchor[j]
        if '_hip_' in name:
            upper = [b for b in range(1, model.nbody)
                     if not any(p in model.body(b).name for p in ('thigh', 'shin', 'foot'))]
            out[name] = 0.5 * g * sum(model.body_mass[b] * max(data.xipos[b][2] - anchor[2], 0.0)
                                      for b in upper)
        elif any(p in name for p in ('_ankle_', '_knee')):
            out[name] = 0.5 * total * g * max(com[2] - anchor[2], 0.0)
        else:
            b = model.jnt_bodyid[j]
            lever = data.subtree_com[b] - anchor
            out[name] = float(model.body_subtreemass[b] * g * np.linalg.norm(lever))
    return out
