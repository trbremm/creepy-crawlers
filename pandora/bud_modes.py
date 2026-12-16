"""Reconstruct every birth from its oriented parent edge. Linear modes use reciprocal incidence."""

from .bud_probes import read, Path, np, torch, Unary, anatomy


def geometry(board, parents):
    xyz = np.zeros((112, 3))
    xyz[:48] = board["geometry"]["xyz"]
    edge = [(i, j) for i, j, _ in board["bonds"]]
    for k, index in enumerate(parents):
        i, j = edge[index]
        centre = (xyz[i] + xyz[j]) / 2
        axis = xyz[j] - xyz[i]
        length = np.linalg.norm(axis)
        axis /= length
        delta = xyz[: 48 + k] - centre
        side = delta - (delta @ axis)[:, None] * axis
        mag = np.linalg.norm(side, axis=1)
        dist = np.linalg.norm(delta, axis=1)
        dist[mag < 1e-8] = np.inf
        ref = dist.argmin()
        if not np.isfinite(dist[ref]):
            raise ValueError("degenerate reference")
        xyz[48 + k] = centre - 0.5 * length * side[ref] / mag[ref]
        edge.extend([(i, 48 + k), (48 + k, j)])
    return xyz, np.asarray(edge)


def modes(path, g):
    torch.set_num_threads(1)
    c = Unary(anatomy()[1])
    a = np.load(path / f"lifetime-{g}.npz")
    ratio = torch.from_numpy(a["k"].flatten() / a["mass"].flatten()).double().sqrt()
    rows = []
    geometry_rows = []
    cache = {}

    def measure(edge):
        n = len(edge)
        A = torch.zeros((48 + (n - 107) // 2, n), dtype=torch.float64)
        A[edge[:, 0], torch.arange(n)] = 1
        A[edge[:, 1], torch.arange(n)] = 1
        K = 0.93 * torch.eye(n, dtype=torch.float64) - 0.425 * (
            A.T @ (A / A.sum(1, keepdim=True).clamp(min=1))
        )
        K[:107] *= ratio[:, None]
        K[:, :107] *= ratio
        lam = torch.linalg.eigvalsh(K)
        poles = (1.92 - lam) / 2
        radius = torch.sqrt(
            torch.maximum(poles.square(), torch.full_like(lam, 0.92)) - 0.92
        )
        peak = (
            torch.maximum((poles + radius).abs(), (poles - radius).abs())
            .clamp_min(0.92**0.5)
            .max()
        )
        angles = torch.acos((poles / 0.92**0.5).clamp(-1, 1))
        return [
            float(angles.min()),
            float(angles.max()),
            float(-1 / peak.log()),
            float(lam.sum().square() / lam.square().sum()),
        ]

    for i, n in enumerate(a["count"]):
        parents = a["parents"][i, :n].tolist()
        geo, edge = geometry(c.board, parents)
        geometry_rows.append(geo)
        np.testing.assert_array_equal(edge, a["end"][i, : len(edge)])
        for k in range(n + 1):
            key = tuple(parents[:k])
            if key not in cache:
                cache[key] = measure(edge[: 107 + 2 * k])
            rows.append([i, k, *cache[key]])
    np.savez_compressed(path / f"modes-{g}.npz", xyz=geometry_rows, measurements=rows)
    print(g, len(rows), flush=True)


if __name__ == "__main__":
    import sys

    for g in range(4):
        modes(Path(sys.argv[1]), g)
