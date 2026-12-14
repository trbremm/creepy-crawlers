"""Project Einstein 01. Replay the lab router at fixed physical lengths."""
import json
import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np
import torch

HERE = Path(__file__).resolve().parent
TREE = HERE.parent / "ribbon/tree"
sys.path.insert(0, str(TREE))
import geom
import router_school as school


def geometry(k):
    plane = "hyp" if k else "flat"
    scale = k or 1
    frames, _ = geom.frames(7, .7, scale, plane)
    centers = geom.place(frames, plane, np.array([0j]))[:, 0]

    def distance(a, b):
        return geom.dist(plane, a, b) / scale

    def points(length):
        motif, _ = geom.frames(1, .7, length * scale, plane)
        offsets = geom.place(motif, plane, np.array([0j]))[1:, 0]
        return geom.place(frames[:127], plane, offsets).ravel()

    i, j = np.triu_indices(len(centers), 1)
    parent = (j - 1) // 2
    unrelated = (i != parent) & ((i - 1) // 2 != parent) & (i != (parent - 1) // 2)
    crowd = int(np.sum(unrelated & (distance(centers[i], centers[j]) < 1.6)))

    sockets = points(.5)
    receivers = centers[1:, None]
    radial = distance(receivers, sockets)
    # Translate each emitter to the origin before measuring the angle.
    def local(z):
        return (z - sockets) / (1 - sockets.conj() * z) if k else z - sockets

    angle = np.abs(np.angle(local(receivers) / local(points(.62))))
    cone = np.where(angle <= np.deg2rad(25), radial, np.inf)
    np.testing.assert_allclose(cone.diagonal(), .5, atol=1e-10)
    if k == 1:
        # Independent check against the school's three-distance cone.
        tip = distance(receivers, points(.62))
        dot = np.cosh(radial)*np.cosh(.12) - np.cosh(tip)
        mask = dot >= np.cos(np.deg2rad(25))*np.sinh(radial)*np.sinh(.12)
        np.testing.assert_array_equal(mask, np.isfinite(cone))
    cut = np.where(np.eye(len(cone), dtype=bool), cone, np.inf)
    return crowd, dict(radial=radial, cone=cone, cut=cut)


@torch.no_grad()
def main():
    torch.set_num_threads(1)
    weights = json.loads((TREE / "results/router_mixed_reach_20261211.json").read_text())["weights"]
    rows = []
    for tenth in range(10, -1, -1):
        k = tenth / 10
        crowd, arms = geometry(k)
        for arm, distances in arms.items():
            matrix = torch.tensor(distances, dtype=torch.float32)
            scores = []
            # Replace only the layout. One centered emitter per socket.
            with patch.object(school, "layout", return_value=(None, matrix)):
                for seed in (1, 2, 3):
                    model = school.Router()
                    model.load_state_dict({key: torch.tensor(v) for key, v in weights[f"hyp:{seed}"].items()})
                    model.radius.fill_(.8)
                    score = school.score(model, 7, "hyp" if k else "flat", 1, seed,
                                         .5, placement=4611, use_phase=False)
                    scores.append({key: score[key] for key in ("seed", "fresh", "changed")})
            stray = int((distances < .8).sum() - len(distances))
            rows.append(dict(k=k, K=round(-k*k, 2), crowd=crowd, arm=arm,
                             stray_inside_radius=stray, scores=scores))
            print(k, crowd, arm, stray, [(s["fresh"], s["changed"]) for s in scores])
    (HERE / "results.json").write_text(json.dumps(rows, indent=2) + "\n")


if __name__ == "__main__":
    main()
