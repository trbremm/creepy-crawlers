"""Tree-shaped volumes in the hyperbolic plane and in the flat plane (owner, 2026-12-07: shapes that share the problem's own pattern; the saddle
in its 'saddle everywhere' form). Every node of a binary tree gets a frame g (an isometry of its plane); a child's frame is its parent's frame,
turned by +-ALPHA, then moved forward by ELL:  g_child = g_parent o rot(+-ALPHA) o fwd(ELL).  In the hyperbolic plane (Poincare disk) these are
Moebius maps; in the flat plane, rotations and translations. Because the same two steps make every child, in the hyperbolic plane every node's
surroundings are an exact copy of every other's, as long as branches do not come back within reach of each other; in the flat plane the tree has
less and less room as it grows (2^depth nodes on a circle that grows only linearly), so far branches crowd in."""
import numpy as np

def mob(a, b):  # z -> (a z + b) / (conj(b) z + conj(a)),  |a|^2 - |b|^2 = 1
    return np.array([[a, b], [np.conj(b), np.conj(a)]], complex)

def hyp_rot(t): return mob(np.exp(1j * t / 2), 0)
def hyp_fwd(l): return mob(np.cosh(l / 2), np.sinh(l / 2))
def hyp_apply(M, z): return (M[0, 0] * z + M[0, 1]) / (M[1, 0] * z + M[1, 1])
def hyp_dist(u, v): return 2 * np.arctanh(np.clip(np.abs(u - v) / np.abs(1 - np.conj(u) * v), 0, 1 - 1e-15))

def euc_rot(t): return ('r', t)
def frames(depth, alpha, ell, geo):
    """list of node frames, breadth first (node 0 = root, children of i: 2i+1, 2i+2); and each node's depth"""
    if geo == 'hyp':
        R = [hyp_rot(alpha) @ hyp_fwd(ell), hyp_rot(-alpha) @ hyp_fwd(ell)]; F = [np.eye(2, dtype=complex)]
        for i in range(2 ** depth - 1 - 0):
            if 2 * i + 2 >= 2 ** (depth + 1) - 1: break
            F += [F[i] @ R[0], F[i] @ R[1]]
    else:                         # flat: frame = (position complex, heading angle)
        F = [(0j, 0.0)]
        for i in range(2 ** depth - 1):
            p, h = F[i]
            for s in (1, -1): hh = h + s * alpha; F.append((p + ell * np.exp(1j * hh), hh))
    d = [int(np.floor(np.log2(i + 1))) for i in range(len(F))]
    return F, d

def place(F, geo, local):
    """local: motif points as complex numbers in the node's own frame (hyperbolic: in the disk near 0; flat: offsets) -> positions (nodes x K)"""
    if geo == 'hyp': return np.stack([hyp_apply(M, local) for M in F])
    return np.stack([p + local * np.exp(1j * h) for p, h in F])

def dist(geo, u, v): return hyp_dist(u, v) if geo == 'hyp' else np.abs(u - v)
