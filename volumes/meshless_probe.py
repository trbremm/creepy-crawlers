"""Measure reference-frame strain from local meshless neighborhoods."""

from datetime import datetime, timezone
from itertools import product
import json
from pathlib import Path

import numpy as np


SEEDS = (31, 47, 59)
COUNTS = (32, 64, 128)
SCALES = dict(line=(1, 0, 0), sheet=(1, 1, 0), volume=(1, 1, 1), near_sheet=(1, 1, 1e-5))
DEFORMATIONS = {
    "translation": np.eye(3),
    "rotation": np.eye(3),
    "stretch": np.diag((1.2, 1, 1)),
    "shear": np.array([[1., 0.25, 0], [0, 1, 0], [0, 0, 1]]),
    "compression": np.diag((0.8, 1, 1)),
}


def rotation(rng):
    q, _ = np.linalg.qr(rng.normal(size=(3, 3)))
    q[:, -1] *= np.linalg.det(q)
    return q


def estimate(rest, current, ids=None):
    """Weighted local affine least squares on the supported reference subspace."""
    delta = rest[:, None] - rest[None, :]
    distances = np.sum(delta**2, axis=-1)
    if ids is not None:
        distances[ids[:, None] != ids[None, :]] = np.inf
    neighbors = np.argsort(distances, axis=1, kind="stable")[:, :16]
    radii = np.take_along_axis(distances, neighbors, axis=1)
    weights = np.exp(-scaled_distances(radii))
    weights /= weights.sum(axis=1, keepdims=True)
    strains, ranks, support = [], [], []
    for indices, w in zip(neighbors, weights, strict=True):
        x, y = rest[indices], current[indices]
        x = (x - w @ x) * np.sqrt(w[:, None])
        y = (y - w @ y) * np.sqrt(w[:, None])
        _, spectrum, vh = np.linalg.svd(x, full_matrices=False)
        rank = int(np.count_nonzero(spectrum > 1e-3 * spectrum[0]))
        basis = vh[:rank].T
        gradient_t = np.linalg.lstsq(x @ basis, y, rcond=None)[0]
        intrinsic = (gradient_t @ gradient_t.T - np.eye(rank)) / 2
        strains.append(basis @ intrinsic @ basis.T)
        ranks.append(rank)
        support.append((spectrum[:rank] / spectrum[0]).tolist())
    return np.array(strains), np.array(ranks), support, neighbors


def scaled_distances(radii):
    """Normalize squared neighbor distance by each neighborhood's squared radius."""
    return radii / np.maximum(radii[:, -1:], np.finfo(float).tiny)


def stress(e):
    return 2 * e + np.trace(e, axis1=-2, axis2=-1)[..., None, None] * np.eye(3)


def affine_suite(kind, count, seed):
    rng = np.random.default_rng(seed)
    coordinates = rng.uniform(-1, 1, (count, 3))
    rest = coordinates * SCALES[kind]
    reference_frame = rotation(rng)
    rank = {"line": 1, "sheet": 2, "volume": 3, "near_sheet": 2}[kind]
    projection = reference_frame[:, :rank] @ reference_frame[:, :rank].T
    boundary = np.max(np.abs(coordinates[:, :rank]), axis=-1) > 0.8
    cloud = rest @ reference_frame.T
    rows = []
    for name, f in DEFORMATIONS.items():
        q = np.eye(3) if name == "translation" else rotation(rng)
        global_f = q @ f @ reference_frame.T
        current = rest @ (q @ f).T + np.array([3, -2, 0.7])
        target = projection @ (global_f.T @ global_f - np.eye(3)) @ projection / 2
        for sigma in (0, 5e-4):
            observed = current + rng.normal(0, sigma, size=current.shape)
            e, ranks, support, _ = estimate(cloud, observed)
            errors = np.linalg.norm(e - target, axis=(1, 2))
            threshold = 1e-4 if kind == "near_sheet" else 1e-10
            rows.append(dict(kind=kind, point_count=count, seed=seed, deformation=name, noise=sigma,
                             expected_rank=rank, rank_matches=int((ranks == rank).sum()),
                             min_support=min(s[-1] for s in support), median=float(np.median(errors)),
                             max_error=float(errors.max()),
                             edge_max=float(errors[boundary].max()) if boundary.any() else None,
                             stress_max_error=float(np.linalg.norm(stress(e) - stress(target), axis=(1, 2)).max())
                             if rank == 3 else None,
                             clean_pass=bool((ranks == rank).all() and errors.max() <= threshold) if sigma == 0 else None))
    return rows


def patches(count, seed):
    rng = np.random.default_rng(seed)
    local = rng.uniform([0, -0.4, 0], [1, 0.4, 0], (count, 3))
    q = rotation(rng)
    axis = q[:, 0]
    states = {"free": (-0.2, -0.2, -0.2), "clamped": (-0.2, -0.2 / 3, 0), "blocked": (0, 0, 0)}
    rows = []
    for state, u in states.items():
        estimates = []
        for j, k in enumerate((1, 2)):
            du = u[j + 1] - u[j]
            target = ((1 + du)**2 - 1) / 2
            rest = local + [j, 0, 0]
            moved = rest.copy()
            moved[:, 0] += u[j] + du * local[:, 0]
            cloud, current = rest @ q.T, moved @ q.T
            strain, rank, _, _ = estimate(cloud, current)
            axial = np.einsum("i,nij,j->n", axis, strain, axis)
            displacement = (current - cloud).mean(axis=0) @ axis
            expected_displacement = u[j] + du * local[:, 0].mean()
            assert np.all(rank == 2) and np.max(np.abs(axial - target)) < 1e-10
            assert np.isclose(displacement, expected_displacement, atol=1e-10, rtol=0)
            estimates.append(dict(patch=j + 1, axial_strain=float(axial.mean()),
                                  displacement=float(displacement), spring_traction=k * du))
        rows.append(dict(count=count, seed=seed, state=state, patches=estimates))
    return rows


def insulation(count, seed):
    rng = np.random.default_rng(seed)
    x = rng.uniform(-1, 1, (count, 2))
    sheets = np.vstack((np.column_stack((x, np.zeros(count))), np.column_stack((x, np.full(count, 0.05)))))
    labels = np.repeat((0, 1), count)
    moved = sheets.copy()
    moved[:, 0] += np.where(labels == 0, 0.1, -0.1)
    q = rotation(rng)
    results = []
    for insulated in (False, True):
        strains, ranks, _, neighbors = estimate(sheets @ q.T, moved @ q.T, labels if insulated else None)
        norms = np.linalg.norm(strains, axis=(1, 2))
        cross = labels[neighbors] != labels[:, None]
        if insulated:
            assert not cross.any() and (ranks == 2).all() and norms.max() < 1e-10
        results.append(dict(count=count, seed=seed, insulated=insulated, cross_edges=int(cross.sum()),
                            rank3=int((ranks == 3).sum()), mean_strain=float(norms.mean()),
                            max_strain=float(norms.max())))
    return results


def main():
    affine = [row for kind, count, seed in product(SCALES, COUNTS, SEEDS)
              for row in affine_suite(kind, count, seed)]
    material = [row for count, seed in product(COUNTS, SEEDS) for row in patches(count, seed)]
    boundary = [row for count, seed in product(COUNTS, SEEDS) for row in insulation(count, seed)]
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    destination = Path(__file__).with_name("results") / f"meshless_{stamp}.json"
    with destination.open("x", encoding="utf-8") as file:
        json.dump(dict(affine=affine, patches=material, insulation=boundary), file,
                  separators=(",", ":"), allow_nan=False)
        file.write("\n")
    print(destination)


if __name__ == "__main__":
    main()
