"""Direction for the tree from its own links (owner 2026-12-07: option B, "using eigen decomposition to realign or rebalance it").
The leading eigenvector phi of the tree's link matrix (who touches whom: parent-child and sibling links, unsigned) is a coordinate made by
the shape itself; 'up' is where phi increases. Check first that phi increases from every child to its parent at depths 3-7.
Then the hand-built tree of handtree.py with every link that runs DOWNHILL in phi (from higher phi to lower: parent -> child feedback)
weakened by (1 - g): g = 0 is symmetric (handtree 'exact'), g = 1 is one-way ('directed'). The sibling link has no direction (equal phi)
and is weakened with the feedback it belongs to. How much one-way bias is needed to stay exact from 8 to 128 inputs?
   MODE=<perron|drum> python handtree_eig.py -> results/handtree_eig[_drum].json"""
import os, sys, json, math, numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault('GEO', 'hyp'); import twisttree as T
torch.set_default_dtype(torch.float64)


def links(depth):
    n = 2 ** (depth + 1) - 1; A = np.zeros((n, n))
    for c in range(1, n):
        p = (c - 1) // 2; A[c, p] = A[p, c] = 1
        s = c + 1 if c % 2 == 1 else c - 1; A[c, s] = 1
    return A


MODE = os.environ.get('MODE', 'perron')   # perron: leading eigenvector of the link matrix (20:35: peaks below the root);
                                           # drum: first mode of the link Laplacian with the leaves (where inputs enter) clamped at 0


def phi(depth):
    A = links(depth)
    if MODE == 'drum':
        L0 = 2 ** depth - 1; Lap = np.diag(A.sum(1)) - A; w, V = np.linalg.eigh(Lap[:L0, :L0]); v = np.zeros(len(A)); v[:L0] = V[:, 0]
        return v * np.sign(v.sum())
    w, V = np.linalg.eigh(A); v = V[:, -1]; return v * np.sign(v.sum())


def settle(bits, f, depth, g, beta, steps, ph):
    n = 2 ** (depth + 1) - 1; B = bits.shape[0]; L0 = 2 ** depth - 1
    sig = 1.0 - 2.0 * f.double(); h = torch.zeros(B, n); h[:, L0:] = 2 * bits - 1
    inner = torch.arange(L0); c1, c2 = 2 * inner + 1, 2 * inner + 2
    nonroot = torch.arange(1, L0); par = (nonroot - 1) // 2; sib = torch.where(nonroot % 2 == 1, nonroot + 1, nonroot - 1)
    ph = torch.tensor(ph); down = (ph[par] > ph[nonroot]).double()            # the feedback link runs downhill in phi: weaken it
    for _ in range(steps):
        field = torch.zeros(B, n)
        field[:, inner] = 2 + 2 * sig[:, c1] * h[:, c1] + 2 * sig[:, c2] * h[:, c2]
        fb = sig[:, nonroot] * (-1 - sig[:, sib] * h[:, sib] + 2 * h[:, par])
        field[:, nonroot] += (1 - g * down) * fb
        new = 0.5 * h + 0.5 * torch.tanh(beta * field); h[:, :L0] = new[:, :L0]
    return h


if __name__ == '__main__':
    res = dict(check={}, runs={})
    for depth in (3, 4, 5, 6, 7):
        ph = phi(depth); n = len(ph); ok = all(ph[(c - 1) // 2] > ph[c] for c in range(1, n))
        lev = [float(ph[2 ** l - 1]) for l in range(depth + 1)]
        res['check'][depth] = dict(parent_above_child=ok, phi_by_level=lev)
        print(f'depth {depth}: phi rises from every child to its parent: {ok}; phi by level ' + ' '.join(f'{x:.3f}' for x in lev))
    for beta in (1.0, 2.0):
        for g in (0.0, 0.25, 0.5, 0.75, 0.9, 1.0):
            rng = np.random.default_rng(999); r = {}
            for depth in (3, 4, 5, 6, 7):
                f = T.flips(rng, 200, depth); bits = torch.tensor(rng.integers(0, 2, (200, 2 ** depth)), dtype=torch.float64)
                y = T.targets(bits[:, None], f, depth)[:, 0]; p = (settle(bits, f, depth, g, beta, 30 * depth, phi(depth)) > 0).double()
                r[depth] = float((p == y).all(1).double().mean())
            res['runs'][f'b{beta}_g{g}'] = r
            print(f'gain {beta:.0f}  downhill links x{1 - g:.2f}: every node right ' + ' '.join(f'{r[d]:.3f}' for d in (3, 4, 5, 6, 7)), flush=True)
    json.dump(res, open(f'{HERE}/results/handtree_eig' + ('' if MODE == 'perron' else f'_{MODE}') + '.json', 'w'), indent=1)
