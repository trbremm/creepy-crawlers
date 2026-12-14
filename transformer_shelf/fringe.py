"""Run python -m transformer_shelf.fringe. Replays frozen #139 neural outputs."""
from cmath import exp, pi
from itertools import combinations
import json
from .dialect import ROOT, WORLD, Q, Y, freeze
import torch


def key(pair, n, common=0, slip=0, mode="beat"):
    # Same carriers as ribbon/tree/moire_router.launch. Mix locally before pooling.
    values = []
    for lane in pair:
        x = 2*pi*(lane+.5)/n
        a = exp(1j*(16*x+common))
        b = exp(1j*(17*x+common+slip))
        values.append(b if mode == "single" else b*a.conjugate())
    return tuple(sum(z**k for z in values) for k in ([1, 2] if mode == "double" else [1]))


def select(pair, common, slip, mode):
    if mode == "sort":
        return Q.index(tuple(sorted(pair)))
    z, = key(pair, 3, common, slip, mode)
    return min(range(3), key=lambda k: abs(key(Q[k], 3, mode=mode)[0]-z))


def main():
    torch.set_num_threads(1)
    for seed in (29, 47):
        d = freeze(ROOT/f"stage{seed}.pt")
        def score(table, ids):
            return sum(d[table][s][k] == int(Y[i, q])
                       for i, s in enumerate(d["w"]) for q, k in enumerate(ids))
        print(seed, "raw reversed", score("reverse", range(3)), "/24")
        for mode in ("sort", "single", "beat"):
            for common, slip in [(0, 0), (2*pi/3, 0), (0, 2*pi/3)]:
                ids = [select((b, a), common, slip, mode) for a, b in Q]
                assert ids == [select(pair, common, slip, mode) for pair in Q]
                print(mode, round(common, 2), round(slip, 2), ids, score("r", ids), "/24")
    for n in (3, 4, 6, 8):
        for mode in ("beat", "double"):
            groups = {}
            for pair in combinations(range(n), 2):
                k = tuple((round(z.real, 9), round(z.imag, 9)) for z in key(pair,n,mode=mode))
                groups.setdefault(k, []).append(pair)
            print(n, mode, len(groups), "keys", [g for g in groups.values() if len(g)>1])


if __name__ == "__main__":
    main()
