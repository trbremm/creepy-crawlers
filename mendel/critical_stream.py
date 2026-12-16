"""T1 genome for local load following."""
from . import resistance


def write():
    return dict(format='t1-load-follow-v1',founder=resistance.write(),follow_s=.65)


def grow(gene):
    if gene!=write():raise ValueError('invalid load-follow genome')
    board=resistance.grow(gene['founder'])
    board['follow_s']=gene['follow_s']
    return board

