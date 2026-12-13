"""Reference traces for the toy (docs/volume/vernier.html): python -m vernier.export_js

A plain pattern stepper, checked here against the census code, then written as
docs/volume/vernier_data.js.  The page and vernier/check_page.mjs replay every case.
"""
import json
import pathlib

import numpy as np

from .world import contact_map, w1_step, w2_map

DOCS = pathlib.Path(__file__).resolve().parents[1] / "docs" / "volume"


def run(p, q, k, world, mover, A, B, s, ticks, perm=None):
    n = p * q
    ia, jb = contact_map(p, q)
    if perm is not None:
        ia, jb = ia[perm], jb[perm]
    A, B = list(A), list(B)
    ev = ""
    for _ in range(ticks):
        A = [A[-1]] + A[:-1]; B = [B[-1]] + B[:-1]
        i, j = ia[s], jb[s]
        a, b = A[i], B[j]
        e = push = 0
        if world == 1:
            e = push = int(a and b)
        elif a != b:
            e = 1; A[i], B[j] = b, a; push = a - b
        s = (s + (k * push if mover == "events" else k if mover == "clock" else 0)) % n
        ev += str(e)
    return ev, A, B, s


def check_against_census():
    rng = np.random.default_rng(0)
    for p, q in [(3, 4), (5, 6)]:
        n = p * q
        cm = contact_map(p, q)
        for k in range(n):
            a, b, s = int(rng.integers(p)), int(rng.integers(q)), int(rng.integers(n))
            A = [int(i == a) for i in range(p)]; B = [int(j == b) for j in range(q)]
            ev, *_ = run(p, q, k, 1, "events", A, B, s, 3 * n)
            ref = ""
            for _ in range(3 * n):
                a, b, s, e = w1_step(p, q, k, cm, a, b, s)
                ref += str(int(e))
            assert ev == ref
            f, ex, (AA, BB, SS) = w2_map(p, q, k)
            for x in rng.integers(len(f), size=20):
                A = [(int(AA[x]) >> i) & 1 for i in range(p)]; B = [(int(BB[x]) >> j) & 1 for j in range(q)]
                e, A2, B2, s2 = run(p, q, k, 2, "events", A, B, int(SS[x]), 1)
                y = int(f[x])
                assert sum(v << i for i, v in enumerate(A2)) == AA[y] and sum(v << j for j, v in enumerate(B2)) == BB[y] and s2 == SS[y]
                assert e == str(int(ex[x]))


if __name__ == "__main__":
    check_against_census()
    rng = np.random.default_rng(1)
    cases = []
    for p, q in [(3, 4), (4, 5), (5, 6), (5, 7), (7, 8)]:
        n = p * q
        for world in (1, 2):
            for mover in ("events", "clock", "still"):
                for rep in range(8 if mover == "events" else 2):
                    k = int(rng.integers(n))
                    A = [int(x) for x in rng.integers(2, size=p)]; B = [int(x) for x in rng.integers(2, size=q)]
                    if world == 1 and rep % 2 == 0:
                        A = [int(i == 0) for i in range(p)]; B = [int(j == 0) for j in range(q)]
                    s = int(rng.integers(n))
                    perm = [int(x) for x in rng.permutation(n)] if rep == 7 else None
                    ev, A2, B2, s2 = run(p, q, k, world, mover, A, B, s, 2 * n + 7, np.array(perm) if perm else None)
                    cases.append(dict(p=p, q=q, k=k, world=world, mover=mover, A=A, B=B, s=s, scramble=perm,
                                      ev=ev, A2=A2, B2=B2, s2=int(s2)))
    DOCS.joinpath("vernier_data.js").write_text(
        "// written by python -m vernier.export_js; do not edit\n"
        "const VERNIER_CASES = " + json.dumps(cases, separators=(",", ":")) + ";\n"
        "if (typeof module !== 'undefined') module.exports = VERNIER_CASES;\n")
    print(len(cases), "cases")
