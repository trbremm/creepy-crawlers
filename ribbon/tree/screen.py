"""Screen: for each geometry and branch angle, at depths 3..7: how many pairs of nodes that are NOT parent/child/sibling/grandparent come within
import os
reach (1.6) of each other (node centres; 'crowding'), and whether the distances between related nodes are the same at every depth."""
import numpy as np, itertools, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import os; import geom as G
REACH = 1.6
def rel(i, j):
    a, b = sorted((i, j)); par = lambda k: (k - 1) // 2 if k else -1
    if par(b) == a: return 'parent-child'
    if par(a) == par(b): return 'siblings'
    if par(par(b)) == a: return 'grandparent'
    return 'other'
for geo in ('hyp', 'flat'):
    for alpha in (0.5, 0.7, 0.9, 1.2):
        for ell in (1.0,):
            row = []
            for depth in (3, 4, 5, 6, 7):
                F, d = G.frames(depth, alpha, ell, geo); P = G.place(F, geo, np.array([0j]))[:, 0]; n = len(P)
                D = np.array([[G.dist(geo, P[i], P[j]) for j in range(n)] for i in range(n)])
                crowd = sum(1 for i in range(n) for j in range(i + 1, n) if D[i, j] < REACH and rel(i, j) == 'other')
                sib = sorted({round(D[i, j], 3) for i in range(n) for j in range(i + 1, n) if rel(i, j) == 'siblings'})
                row.append(f'd{depth}: crowding {crowd}, sibling distances {sib[:3]}{"..." if len(sib) > 3 else ""}')
            print(f'{geo:4s} alpha {alpha} ell {ell} | ' + ' | '.join(row), flush=True)
