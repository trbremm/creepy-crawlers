"""One local, reversible polarity rule on the existing ring genome."""
from . import rings


def write():
    return dict(format='t1-seam-v1',founder=rings.write(),
                polarity=dict(tau_s=1.,threshold=.10,signal='neighbour_minus_local'))


def grow(gene):
    if gene!=write():raise ValueError('unsupported seam genome')
    board=rings.grow(gene['founder'])
    board['polarity']=gene['polarity'].copy()
    if any(a==b or length<=0 for a,b,length in board['bonds']):raise ValueError('bad seam')
    return board

