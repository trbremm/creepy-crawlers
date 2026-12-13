"""Offline diagnostic of the second returning palm on the fixed .2 schedule."""
import argparse
import json
from pathlib import Path

import mujoco
import numpy as np

from toddler_support_grade import run_world


def diagnose(seed, flip):
    samples = {}
    previous = None
    scale = np.array([1000., 1000. if flip else -1000.])

    def observe(t, i, plant, reflected):
        nonlocal previous
        if not 2400 <= i <= 2901:
            return
        b = t.b
        m, d = b.model, b.data
        # implicitfast leaves previous step contacts, Jacobian geometry and
        # spatial velocities cached. Pair them with the PRE-step qvel.
        if previous is not None:
            hand = b.hands[plant]
            body = int(m.geom_bodyid[hand])
            force = np.zeros(6)
            jac = np.empty((3, m.nv))
            total = 0.
            point = np.zeros(2)
            velocity = np.zeros(2)
            speed = 0.
            count = 0
            for k, contact in enumerate(d.contact):
                if {contact.geom1, contact.geom2} != {hand, b.floor}:
                    continue
                mujoco.mj_contactForce(m, d, k, force)
                weight = float(force[0]/t.weight)
                if weight <= 0:
                    continue
                mujoco.mj_jac(m, d, jac, None, contact.pos, body)
                v = jac @ previous
                omega = d.cvel[body, :3]
                rel = contact.pos - d.subtree_com[m.body_rootid[body]]
                assert np.allclose(v, d.cvel[body, 3:] + np.cross(omega, rel), atol=1e-9, rtol=0)
                count += 1
                total += weight
                point += weight * contact.pos[:2] * scale
                velocity += weight * v[:2] * scale
                speed += weight * np.linalg.norm(v[:2]*scale)
            center = d.geom_xpos[hand, :2]*scale
            values = [total, count, *center]
            if total > .01:
                values.extend([*(point/total), *(velocity/total), speed/total])
            samples[2*(i-1)] = [round(float(x), 9) for x in values]
        previous = d.qvel.copy()

    row, = run_world((seed, flip), observe)
    start = round(row["scores"][1]["touchdown"]*1000)
    assert samples[start][0] > .01 and samples[start-2][0] <= .01
    return dict(result=row, samples={k: v for k, v in samples.items() if k >= start})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    with args.out.open("x") as out:
        for seed in (6811, 6813, 6743):
            for flip in (False, True):
                row = diagnose(seed, flip)
                print(json.dumps(row, allow_nan=False), file=out, flush=True)
                print(seed, flip, len(row["samples"]), flush=True)


if __name__ == "__main__":
    main()
