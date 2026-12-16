"""Simulated local touch zones on the toddler hands and near the knee anchors."""

from xml.etree import ElementTree as ET

if __package__:
    from .toddler_body import toddler_xml
else:
    from toddler_body import toddler_xml


SIDES = ('right', 'left')
KNEE_RANGES_M = {'wide': .06, 'narrow': .02}
PLATFORM_HEIGHT_M = .15


def _vector(values):
    return ' '.join(f'{value:.12g}' for value in values)


def touch_xml(*, platform=False):
    """Add independent touch sensors to a copy of the physical toddler model."""
    root = ET.fromstring(toddler_xml())
    sensor = root.find('sensor')
    bodies = {body.get('name'): body for body in root.iter('body')}

    def zone(body, name, **shape):
        site_name = f'touch_zone_{name}'
        ET.SubElement(body, 'site', name=site_name, rgba='0 0 0 0', **shape)
        ET.SubElement(sensor, 'touch', name=f'touch_{name}', site=site_name)

    for side in SIDES:
        hand = bodies[f'{side}_hand']
        palm = hand.find('geom')
        # A small buffer around the collider covers soft-contact penetration.
        zone(hand, f'{side}_palm', type='ellipsoid', pos=palm.get('pos'),
             size=_vector(float(value) + .001 for value in palm.get('size').split()))
        thigh = bodies[f'{side}_thigh']
        shin = bodies[f'{side}_shin']
        # The shin attachment and knee anchor coincide in the toddler skeleton.
        for segment, body, anchor in (('thigh', thigh, shin.get('pos')), ('shin', shin, '0 0 0')):
            for label, radius in KNEE_RANGES_M.items():
                zone(body, f'{side}_{segment}_{label}', type='sphere', pos=anchor, size=str(radius))
    if platform:
        # A parallel raised surface lets the same body-local force arrive from
        # a nonfloor collider. Its contact material matches the original floor.
        world = root.find('worldbody')
        surface = dict(world.find("geom[@name='floor']").attrib)
        surface.update(name='support_platform', pos=f'0 0 {PLATFORM_HEIGHT_M:g}')
        ET.SubElement(world, 'geom', surface)
    return ET.tostring(root, encoding='unicode')


class SupportTouch:
    """Read local normal force in N from the touch zones without contact lookup."""

    def __init__(self, model):
        names = [f'{side}_palm' for side in SIDES]
        names += [f'{side}_{segment}_{label}' for side in SIDES for segment in ('thigh', 'shin')
                  for label in KNEE_RANGES_M]
        self.addresses = {name: int(model.sensor(f'touch_{name}').adr[0]) for name in names}

    def read(self, data):
        return {name: float(data.sensordata[address]) for name, address in self.addresses.items()}


def support_groups(zones, rear='wide'):
    return {f'{side}_{group}': value for side in SIDES for group, value in (
        ('palm', zones[f'{side}_palm']),
        ('rear', zones[f'{side}_thigh_{rear}'] + zones[f'{side}_shin_{rear}']),
    )}
