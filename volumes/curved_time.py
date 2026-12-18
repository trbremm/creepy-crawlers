"""Distances alter transmission, never the number of hops per tick."""
import numpy as np
from . import chorus_grow as eco, chorus_arrow as arrow


def metric(board, k, shuffle=False):
    # Upper half space, depth r, vertical coordinate exp(-kr)/k.
    # ds^2 = dr^2 + exp(2kr)*(dy^2+dz^2), K=-k^2.
    xyz = board["xyz"]
    idx = board["candidates"]
    r = xyz[:, 0] - .5
    dr = r[:, None] - r[idx]
    transverse = ((xyz[:, None, 1:] - xyz[idx, 1:])**2).sum(2)
    if k:
        q = np.sinh(k*dr/2)**2 + (k/2)**2 * np.exp(k*(r[:, None]+r[idx])) * transverse
        d = 2*np.arcsinh(np.sqrt(q))/k
    else:
        d = np.sqrt(dr**2 + transverse)
    if shuffle:
        rng = np.random.default_rng(board["card"]["seed"])
        for row, active in zip(d, board["open"]):
            row[active] = rng.permutation(row[active])
    return np.exp(-.5*(d/board["geometry"]["bandwidth"])**2)


def weight(base, factor):
    changed = base * factor
    norm = np.abs(changed).sum(1, keepdims=True)
    return changed * (np.abs(base).sum(1, keepdims=True) / np.where(norm, norm, 1))


def pressure(board):
    # Recruitment beyond half occupancy increases transverse expansion.
    return board["geometry"]["max_k"] * max(0., 2*board["open"].mean()-1)


def develop(board, curved):
    base = board["weights"]
    history = []
    for e in range(board["rule"]["episodes"]):
        k = pressure(board) if curved else 0.
        masked = np.where(board["open"], base, 0.)
        board["weights"] = weight(masked, metric(board, k))
        history.append(dict(k=float(k), **eco.episode(board, 100+e, "echo")))
    board["weights"] = base
    return history


def circuit(board, k, shuffle=False):
    idx, base, levels, inlet = arrow.layered(eco.as_volume(board),
                                             board["geometry"]["slices"], "arrow")
    w = weight(base, metric(board, k, shuffle))
    assert np.array_equal(w != 0, base != 0)
    np.testing.assert_allclose(abs(w).sum(1), abs(base).sum(1), atol=1e-12)
    return idx, w, levels, inlet


def lesions(circuit):
    # One forward and one closest-strength lateral per eligible receiver
    # at the middle boundary. Replace equal absolute mass in each pair.
    idx, w, levels, _ = circuit
    f, l = w.copy(), w.copy()
    for i in np.flatnonzero(levels == 2):
        a = np.flatnonzero((levels[idx[i]] == 1) & (w[i] != 0))
        b = np.flatnonzero((levels[idx[i]] == 2) & (w[i] != 0))
        if a.size and b.size:
            u, v = min(((u,v) for u in a for v in b),
                       key=lambda p: abs(abs(w[i,p[0]])-abs(w[i,p[1]])))
            amount = min(abs(w[i,u]), abs(w[i,v]))
            f[i,u] -= np.sign(w[i,u])*amount
            l[i,v] -= np.sign(w[i,v])*amount
    np.testing.assert_allclose(abs(f).sum(1), abs(l).sum(1))
    return f, l


def propagate(board, circuit, values, noise, saved=None):
    idx, w, levels, inlet = circuit
    drive = board["inp"] * inlet / board["inp"][inlet > 0].std()
    x = np.zeros((len(values), len(idx))) if saved is None else saved.copy()
    for t, eta in enumerate(noise):
        z = board["rule"]["gain"] * np.einsum("ij,bij->bi", w, x[:, idx]) + board["bias"]
        if t == 0 and saved is None:
            z += 1.2*(values[:, None]-.5)*drive
        x = np.tanh(z + board["card"]["noise"]*eta)
        yield x


def fit(states, outcomes):
    # Supervised contacts from the terminal slice. No target in predict().
    center = states.mean(0)
    h = states-center
    contacts = np.linalg.solve(h.T@h + .01*np.eye(h.shape[1]), h.T@outcomes)
    return center, contacts


def predict(states, head):
    center, contacts = head
    return (states-center) @ contacts > 0
