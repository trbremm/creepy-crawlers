"""Bounded motor plasticity over existing branch growth. No task vocabulary."""
import math
from .branch_field import association, grow_association


def write():
    return dict(format='branch-motor-v1', tissue=association(), rate=.18,
                discount=.96, explore=.16, spread=1)


def grow(card, ports, seed):
    from volumes.motor_branch import MotorBranch
    if (type(card) is not dict or set(card) != set(write()) or
            card['format'] != write()['format'] or type(card['spread']) is not int or
            card['spread'] not in (0, 1) or type(seed) is not int or
            any(type(card[k]) is not float or not math.isfinite(card[k])
                or not 0 <= card[k] <= 1 for k in ('rate', 'discount', 'explore'))):
        raise ValueError('Invalid motor genome')
    tissue = grow_association(card['tissue'], ports)
    return MotorBranch(dict(card, tissue=tissue.card), tissue, seed)
