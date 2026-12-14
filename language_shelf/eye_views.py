"""Freeze the world and turn the eye pair. No motion or training."""
import json
import numpy as np
from bug import bug


def views(points):
    return [bug.SK.eyes(np.zeros(2), yaw, np.array(points)).tolist()
            for yaw in (0, np.pi, np.pi/4)]


def experiment():
    see = bug.SK.SEE
    rt = np.sqrt(2)
    far = see-(see-.9)/rt
    near = see-(see-5)*rt
    scenes = dict(side=([[0, .9]], [[far/rt, far/rt]]),
                  pair=([[near, 0]], [[5/rt, 5/rt], [5/rt, -5/rt]]))
    collisions = {}
    for key, (one, other) in scenes.items():
        a, b = views(one), views(other)
        collisions[key] = dict(points=[one, other], views=[a, b],
                               same=[np.allclose(x, y, atol=1e-12, rtol=0) for x, y in zip(a, b)])
    # Ask about each point before the per-eye maximum, then combine the decisions.
    separate = {}
    for key, pair in scenes.items():
        separate[key] = [bool(any(np.linalg.norm(views([p])[0]) >= 1-1/see
                                  for p in points)) for points in pair]
    errors = [0, 0]
    peak = 0.
    for r in (.9, 1.1, 5):
        for phi in np.deg2rad(np.arange(360)):
            readings = views([[r*np.cos(phi), r*np.sin(phi)]])
            for i in range(2):
                distance = see * (1-np.linalg.norm(readings[:i+1]))
                errors[i] += int((distance <= 1) != (r <= 1))
            peak = max(peak, abs(float(distance)-r))
    return dict(collisions=collisions, single_errors=errors, peak=peak, separate=separate)


if __name__ == "__main__":
    print(json.dumps(experiment(), indent=2))
