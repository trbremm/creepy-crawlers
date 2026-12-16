"""Frankenbolt's local motion prediction experiment."""
from . import hypercloud


def write():
    return dict(format='bolt-drift-v1', founder=hypercloud.write(), taps=5,
                ridge=.25, relaxation_s=1., coupling=.32)


def grow(card):
    if card!=write():raise ValueError('invalid drift genome')
    b=hypercloud.grow(card['founder'])
    b['drift']={k:card[k] for k in ('taps','ridge','relaxation_s','coupling')}
    return b

