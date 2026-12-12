"""Static test worlds for the human biped and diagnostic ground truth."""
from dataclasses import dataclass
from math import tan, radians
from xml.etree import ElementTree as ET


@dataclass(frozen=True)
class TerrainFixture:
    """World axes are +x along the course, +y across it and +z up."""

    kind: str = 'flat'

    def __post_init__(self):
        if self.kind not in ('flat', 'ramp', 'step', 'stairs'):
            raise ValueError(f'unknown terrain fixture: {self.kind!r}')

    @property
    def edge_x(self):
        return 0.8

    @property
    def half_width(self):
        return 1.0

    @property
    def ramp_run(self):
        return 2.4

    @property
    def ramp_rise(self):
        return self.ramp_run * tan(radians(3.0))

    @property
    def treads(self):
        x = self.edge_x
        if self.kind == 'ramp':
            return ((x + self.ramp_run, x + 2 * self.ramp_run, self.ramp_rise),)
        if self.kind == 'step':
            return ((x, x + 2.4, 0.045),)
        if self.kind == 'stairs':
            return ((x, x + 0.32, 0.045),
                    (x + 0.32, x + 0.64, 0.090),
                    (x + 0.64, x + 3.04, 0.135))
        return ()

    def diagnostic_height(self, x, y):
        """Top height in metres at a world (x, y). For scoring fixtures."""
        if abs(y) > self.half_width:
            return 0.0
        if self.kind == 'ramp' and self.edge_x <= x < self.edge_x + self.ramp_run:
            return (x - self.edge_x) * self.ramp_rise / self.ramp_run
        return next((height for start, end, height in self.treads if start <= x < end), 0.0)

    def model_xml(self, human_path):
        """Append fixed collision geoms to the human model."""
        root = ET.parse(human_path).getroot()
        world = root.find('worldbody')
        collision = {'contype': '1', 'conaffinity': '2', 'rgba': '.6 .49 .35 1'}
        if self.kind == 'ramp':
            width, run, rise = self.half_width, self.ramp_run, self.ramp_rise
            vertices = [(x, y, z) for y in (-width, width)
                        for x, z in ((0, 0), (run, 0), (run, rise))]
            asset = ET.Element('asset')
            root.insert(list(root).index(world), asset)
            ET.SubElement(asset, 'mesh', name='terrain_wedge',
                          vertex=' '.join(str(v) for point in vertices for v in point))
            ET.SubElement(world, 'geom', name='terrain_ramp', type='mesh',
                          mesh='terrain_wedge', pos=f'{self.edge_x} 0 0', **collision)
        for i, (start, end, height) in enumerate(self.treads):
            ET.SubElement(world, 'geom', name=f'terrain_tread_{i}', type='box',
                          pos=f'{(start + end)/2} 0 {height/2}',
                          size=f'{(end - start)/2} {self.half_width} {height/2}', **collision)
        return ET.tostring(root, encoding='unicode')
