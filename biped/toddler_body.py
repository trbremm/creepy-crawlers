"""Experimental toddler proportions on the human spatial skeleton."""

from pathlib import Path
from xml.etree import ElementTree as ET


ADULT_XML = Path(__file__).with_name('human_spatial.xml')
# Per link: parent-to-joint position scale, local shape scale, mass (kg).
# These are simulation settings. The adult model supplies the joint axes,
# ranges and names, contact materials, and sensor sites.
LINKS = {
    'pelvis': ((1, 1, 1), (.59, .59, .56), 1.70),
    'thigh': ((1, .60, 1), (.53, .53, .48), 1.43),
    'shin': ((1, 1, .48), (.53, .53, .48), .68),
    'foot': ((1, 1, .48), (.56, .64, .56), .24),
    'abdomen': ((1, 1, .52), (.57, .57, .52), 1.45),
    'chest': ((1, 1, .52), (.57, .57, .52), 2.45),
    'upper_arm': ((1, .57, .52), (.56, .56, .49), .295),
    'forearm': ((1, 1, .49), (.56, .56, .49), .165),
    'hand': ((1, 1, .49), (.66, .64, .60), .065),
    'head': ((1, 1, 1), (.73, .73, .73), 1.65),
}
TORQUE_SCALE = .10
DAMPING_SCALE = .07
ARMATURE_SCALE = .05
NEUTRAL_SOLE_PENETRATION = .0005
FALL_HEIGHT_FRACTION = .60


def _values(element, attr):
    return tuple(map(float, element.attrib[attr].split()))


def _set_values(element, attr, values):
    element.set(attr, ' '.join(f'{value:.12g}' for value in values))


def _scale(element, attr, factors):
    if attr in element.attrib:
        values = _values(element, attr)
        _set_values(element, attr, (value * factors[i % 3] for i, value in enumerate(values)))


def toddler_xml():
    """Return a MuJoCo model with toddler proportions and adult port names."""
    root = ET.parse(ADULT_XML).getroot()
    root.set('model', 'toddler_spatial_biped')
    bodies = {body.attrib['name']: body for body in root.iter('body')}
    for name, body in bodies.items():
        kind = name.removeprefix('right_').removeprefix('left_')
        position, shape, mass = LINKS[kind]
        _scale(body, 'pos', position)
        geom = body.find('geom')
        for attr in ('pos', 'size', 'fromto'):
            _scale(geom, attr, shape)
        geom.set('mass', str(mass))
        if kind == 'hand':
            geom.set('name', name.removesuffix('_hand') + '_palm')
        for site in body.findall('site'):
            _scale(site, 'pos', shape)
        for joint in body.findall('joint'):
            _scale(joint, 'pos', shape)
            for attr, factor in (('damping', DAMPING_SCALE), ('armature', ARMATURE_SCALE)):
                joint.set(attr, f'{float(joint.attrib[attr]) * factor:.12g}')

    # Keep the neck pivot on the scaled chest's neck site.
    neck = bodies['chest'].find("site[@name='neck_base']")
    neck_pivot = _values(bodies['head'].find('joint'), 'pos')[2]
    _set_values(bodies['head'], 'pos', (0, 0, _values(neck, 'pos')[2] - neck_pivot))

    # Set the neutral pelvis height from the transformed leg and sole geometry.
    leg_z = sum(_values(bodies[name], 'pos')[2] for name in ('right_thigh', 'right_shin', 'right_foot'))
    sole = bodies['right_foot'].find('geom')
    sole_bottom_z = _values(sole, 'pos')[2] - _values(sole, 'size')[2]
    pelvis_height = -leg_z - sole_bottom_z - NEUTRAL_SOLE_PENETRATION
    _set_values(bodies['pelvis'], 'pos', (0, 0, pelvis_height))

    for motor in root.iter('motor'):
        _set_values(motor, 'ctrlrange', (bound * TORQUE_SCALE for bound in _values(motor, 'ctrlrange')))
    return ET.tostring(root, encoding='unicode')
