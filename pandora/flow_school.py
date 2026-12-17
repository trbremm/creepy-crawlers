"""Inject dye into board 214 and measure when a distant site can learn."""
import argparse
import json

from mendel.branch_field import flowing, grow_priority
from .priority_school import PATHS, present, train, trials

SOURCE = (5, 7, 1)
TARGET = (4, 6, 2)


def board():
    return next(row for row in json.loads(PATHS.read_bytes()) if row['seed'] == 214)


def run(row, *, drift=.75, diffusion=0., uptake=.125, ticks=5, cut=False, pulse=-1):
    if ticks < 0:
        raise ValueError('Negative time')
    net = grow_priority(flowing(drift=drift, diffusion=diffusion, uptake=uptake), row['ports'])
    train(row, net.field)
    net.field.settle((1,-1,1,-1), cut=True)
    # Inject one unit on the current-input channel in background zero.
    net.deposit(SOURCE, 1)
    flow = net.field.flow
    # Temporarily close the forward face at the second voxel during transport.
    cell = net.field.tissue[4,7,1]
    strength = cell[8]
    if cut:
        cell[8] = 0
    history = []
    for t in range(ticks+1):
        history.append(dict(t=t, mobile=sum(flow.mobile.values()),
                            at_target=flow.mobile.get((TARGET,1), 0.),
                            tag=net.tags.get((TARGET,0), [0.,0.])[1]))
        if t < ticks:
            net.tick(())
    cell[8] = strength
    # Isolate a single plastic receiver. No other tags may influence this payment.
    net.tags = {k:v for k,v in net.tags.items() if k == (TARGET,0)}
    net.consequence(pulse)
    _, replies = present(net, trials(row,0)[1])
    return dict(history=history, replies=replies)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--drift', type=float, default=.75)
    parser.add_argument('--diffusion', type=float, default=0.)
    parser.add_argument('--uptake', type=float, default=.125)
    parser.add_argument('--ticks', type=int, default=5)
    parser.add_argument('--cut', action='store_true')
    parser.add_argument('--pulse', type=int, choices=(-1,0,1), default=-1)
    args = parser.parse_args()
    print(json.dumps(run(board(), **vars(args)), indent=2))
