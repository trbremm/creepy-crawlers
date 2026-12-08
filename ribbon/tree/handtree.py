"""Hand-built twist tree (owner 2026-12-07 "Yes", LOG 20:27): before more training, can the SHAPE do OR + twist at all?
Level: the tree's connections, not yet its point geometry. One unit per node, activity s in (-1, 1) (the phase code: +1 on, -1 off);
a twist on an edge flips the sign of every link across it. Links are symmetric (as in the volumes: they depend only on distance), the same
rule at every node, leaves held at +-1, settle from 0 with h <- (1-a) h + a tanh(beta * field).
The rule: z = OR(a, b) is exactly the lowest point of a pairwise energy (0/1 values: H = a + b + z + ab - 2az - 2bz; H = 0 iff z = a OR b,
H >= 1 otherwise). In +-1 spins: 4H = 3 + a + b - 2z + ab - 2az - 2bz. With twists, a -> sigma_a * s_a. The field on a node is minus the
slope of 4H summed over the two triples it belongs to:
  as a parent (own gate):   2 + 2 sa' + 2 sb'                 (sa' = sigma_a * s_a: the child as the parent reads it)
  as a child (parent's gate): sigma * (-1 - sb' + 2 s_parent)   (feedback; sb' its sibling as read by the parent)
The root has no parent term (no neighbour above), which is what a shared local rule gives it.
VARIANTS: exact (both terms); nosib (feedback without the sibling term: siblings may be out of reach in the volume); directed (no feedback:
a direction term, as the ribbon's axis term; sanity check). Scored as twisttree.py: every node right on 200 random twisted trees per depth.
   python handtree.py -> results/handtree.json"""
import os, sys, json, math, numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault('GEO', 'hyp'); import twisttree as T
torch.set_default_dtype(torch.float64)


def settle(bits, f, depth, kind, beta, steps, a_upd=0.5, noise=0.0, rng=None):
    """bits (B, L) 0/1, f (B, n) twists (edge into node). Returns activity (B, n)."""
    n = 2 ** (depth + 1) - 1; B = bits.shape[0]; L0 = 2 ** depth - 1
    sig = 1.0 - 2.0 * f.double(); h = torch.zeros(B, n); h[:, L0:] = 2 * bits - 1
    inner = torch.arange(L0); c1, c2 = 2 * inner + 1, 2 * inner + 2
    nonroot = torch.arange(1, L0); par = (nonroot - 1) // 2; sib = torch.where(nonroot % 2 == 1, nonroot + 1, nonroot - 1)
    for _ in range(steps):
        field = torch.zeros(B, n)
        field[:, inner] = 2 + 2 * sig[:, c1] * h[:, c1] + 2 * sig[:, c2] * h[:, c2]
        if kind in ('exact', 'nosib'):
            sb = sig[:, sib] * h[:, sib] if kind == 'exact' else 0.0
            field[:, nonroot] += sig[:, nonroot] * (-1 - sb + 2 * h[:, par])
        new = (1 - a_upd) * h + a_upd * torch.tanh(beta * field)
        if noise: new = new + noise * torch.randn(B, n, generator=rng)
        h[:, :L0] = new[:, :L0]                                    # leaves stay clamped
    return h


def score(kind, beta, mult, rng_seed=999):
    rng = np.random.default_rng(rng_seed); out = {}
    for depth in (3, 4, 5, 6, 7):
        f = T.flips(rng, 200, depth); bits = torch.tensor(rng.integers(0, 2, (200, 2 ** depth)), dtype=torch.float64)
        y = T.targets(bits[:, None], f, depth)[:, 0]; h = settle(bits, f, depth, kind, beta, mult * depth)
        p = (h > 0).double(); n = y.shape[1]; lev = torch.tensor([int(math.floor(math.log2(i + 1))) for i in range(n)])
        out[depth] = dict(all_nodes=float((p == y).all(1).double().mean()), root=float((p[:, 0] == y[:, 0]).double().mean()),
                          by_level=[float((p[:, lev == l] == y[:, lev == l]).double().mean()) for l in range(depth + 1)],
                          undecided=float((h.abs() < 0.5).double().mean()))
    return out


if __name__ == '__main__':
    res = {}
    for kind in ('directed', 'exact', 'nosib'):
        for beta in (0.5, 1.0, 2.0, 4.0):
            for mult in (6, 30):
                r = score(kind, beta, mult); res[f'{kind}_b{beta}_m{mult}'] = r
                print(f'{kind:8s} gain {beta:3.1f} settle {mult:2d}x depth: every node right ' + ' '.join(f'{r[d]["all_nodes"]:.3f}' for d in (3, 4, 5, 6, 7))
                      + f' | root d3 {r[3]["root"]:.3f} d7 {r[7]["root"]:.3f} | undecided d7 {r[7]["undecided"]:.3f}', flush=True)
    json.dump(res, open(f'{HERE}/results/handtree.json', 'w'), indent=1)
