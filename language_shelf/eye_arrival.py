"""Single target eye controls. Distances are used for scoring and the reference only."""
import json
from itertools import product
import numpy as np
import torch

from bug import bug
from .arrival import run
from .relative_live import reader


def norm(eyes):
    return np.linalg.norm(eyes) >= 1 - 1/bug.SK.SEE


def summed(eyes):
    return sum(eyes) >= np.sqrt(2) * (1 - 1/bug.SK.SEE)


def panel():
    d = 4/np.sqrt(2)
    scenes = dict(front=[[.9, 0]], side=[[0, .9]], pair=[[d, d], [d, -d]])
    report = {}
    for name, points in scenes.items():
        eyes = bug.SK.eyes(np.zeros(2), 0., np.array(points))
        report[name] = dict(eyes=eyes.tolist(), norm=bool(norm(eyes)), summed=bool(summed(eyes)),
                            arrived=bool(min(np.linalg.norm(points, axis=1)) <= 1))
    return report


def compare(seed, x, y, horizon=520):
    torch.set_num_threads(1)
    _, v = reader(False, True)

    def simulate(sensor):
        return run(v, seed, x, sensor=sensor, side=y, horizon=horizon)

    ref, expected = simulate(None)
    row = dict(seed=seed, layout=[x, y], hits=ref["hit"], switch=ref["switch"])
    for read in (norm, summed):
        obs, trace = simulate(read)
        row[read.__name__] = dict(switch=obs["switch"], hits=obs["hit"], exact=trace == expected)
    return row


def close_panel():
    return [dict(degrees=a, **compare(seed, .8*np.cos(np.deg2rad(a)),
                                     .8*np.sin(np.deg2rad(a)), 20))
            for seed, a in product((11, 29, 47), (0, 30, -30, 90, -90))]


def experiment():
    return dict(panel=panel(), trials=[compare(seed, x, y) for seed, (x, y) in
                                      product((11, 29, 47), ((5, -3), (8, -3), (7, 3)))])


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", nargs=2, type=float, metavar=("X", "Y"))
    parser.add_argument("--close", action="store_true")
    parser.add_argument("--seed", type=int, default=11)
    args = parser.parse_args()
    result = (compare(args.seed, *args.target) if args.target else
              close_panel() if args.close else experiment())
    print(json.dumps(result, indent=2, default=float))
