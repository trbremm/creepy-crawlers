"""The resistance genome with its fatigue floor derived from the dent formula (log 2026-12-16 21:45).

Under a sustained load l the resistance settles at r*(l); a latch crosses in silence iff the resting
load reaches L_c, the root of l^2 + l(theta Tf/Tr - low) - theta^2 Tf/Tr = 0. The floor is chosen so
that L_c is 1.25 x the worst resting load the ring port can produce (0.0466), not by search."""
from . import seams

QUIET = 0.0466     # frankenbolt-dents/theory.py: worst |L*| in silence over all ring states
MARGIN = 1.25


def floor(theta=.1, fatigue_s=2., recovery_s=30., quiet=QUIET, margin=MARGIN):
    lc = margin*quiet
    return round(lc+theta*fatigue_s/recovery_s-theta*theta*fatigue_s/(recovery_s*lc), 4)


def write():
    return dict(format='t1-resistance-safe-v1', founder=seams.write(),
                material=dict(low=floor(), high=.18, fatigue_s=2., recovery_s=30., stiffen=.5),
                derivation=dict(quiet=QUIET, margin=MARGIN))


def grow(gene):
    if gene != write():
        raise ValueError('unsupported resistance genome')
    board = seams.grow(gene['founder'])
    board['resistance'] = gene['material'].copy()
    return board
