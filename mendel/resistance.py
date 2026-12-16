"""One material update for every seam in the polarity genome."""
from . import seams


def write():
    return dict(format='t1-resistance-v1',founder=seams.write(),
                material=dict(low=.04,high=.18,fatigue_s=2.,recovery_s=30.,stiffen=.5))


def grow(gene):
    if gene!=write():raise ValueError('unsupported resistance genome')
    board=seams.grow(gene['founder'])
    board['resistance']=gene['material'].copy()
    return board

