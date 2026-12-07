"""NOT by a twist (owner, 2026-12-07: "I feel like we can create a NOT with what we know so far, just a twisted cylinder").
In the ribbon a half turn at one join turned the carry over (LOG 2026-12-07 04:29 onward). The tree analogue: turn one branch over about its own
length, i.e. the child and its whole subtree become their mirror image (z -> conj z in the child's frame). Distances inside the subtree are
unchanged, so it computes as before; only the join to its parent is different. Every node is the SAME gate, OR, with no gate label; a twisted
edge means the parent reads NOT(child). OR + NOT on any edge expresses every tree-shaped AND/OR/NOT formula (NAND = OR of NOTs), so the
circuit is pure shape. Volume, motif, links and training recipe are treevol.py's (imported); only the geometry and the task are new.
   GEO=<hyp|flat> ALPHA=0.7 SEED=1 python twisttree.py   -> results/twist_<geo>_a<alpha>_s<seed>.json, runs/...pt
Scores at depths 3-7 on random trees (random bits, each edge twisted with prob 1/2):
   twisted   : volume with the twists in its shape, targets with NOTs (the test)
   blind     : same trained volume, twists left out of the shape, same targets (does the volume read the twist?)
   plain     : no twists at all, OR targets (the old OR task as a special case)
   one_edit  : take a tree, flip one random edge's twist; share of trees whose predicted change (exactly the nodes on the path up from that
               edge whose value changes) is what the volume shows (the design test: change the shape, predict the behaviour)"""
import os, sys, json, time, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import treevol as TV, geom as G
GEO, ALPHA, ELL, SEED, K, STEPS = TV.GEO, TV.ALPHA, TV.ELL, TV.SEED, TV.K, TV.STEPS
REACH, BW, A_UPD, NOISE, LR, CEN = TV.REACH, TV.BW, TV.A_UPD, TV.NOISE, TV.LR, TV.CEN
PAT, PER = 8, 8                                   # training batch: 8 twist patterns x 8 inputs
BAL = int(os.environ.get('BAL', '0'))             # 1: training trees built top-down so every node is off as often as on (LOG 18:33); tests stay random
PHASE = float(os.environ.get('PHASE', '0'))       # > 0: phase standard (LOG 19:32), weight of the loss pulling every node's K activities to +P (on) / -P (off)
DIR = float(os.environ.get('DIR', '0'))           # > 0: direction from the shape (LOG 20:36): links running downhill in the drum mode are scaled by (1 - DIR)
UNIQ = float(os.environ.get('UNIQ', '0'))         # > 0: also settle from the worst start (every node in the wrong phase) and score that answer (needs PHASE)
PAIR = int(os.environ.get('PAIR', '0'))           # 1: mirror-paired motif (PLAN_twist.md section 3): points M..K-1 sit at the mirror images of points 0..M-1
TAU = 0.02                                        # softness of 'downhill' (drum mode scaled to max 1)
NAME = (f'twist_{GEO}_a{ALPHA}_s{SEED}' + ('' if STEPS == 4000 else f'_st{STEPS}') + ('_bal' if BAL else '') + (f'_phase{PHASE:g}' if PHASE else '')
        + ('' if K == 8 else f'_K{K}') + (f'_dir{DIR:g}' if DIR else '') + (f'_uniq{UNIQ:g}' if UNIQ else '') + ('_pair' if PAIR else ''))


def make_paired(net):
    """mirror-paired motif: M = K/2 learned positions z_m plus conj(z_m) in the node's frame (real axis = the branch line to the parent).
    A twisted node conjugates its motif, conj([z, conj z]) = [conj z, z]: every point lands exactly on its partner's spot, so a twist is an
    exact swap of roles and the geometry is unchanged. Each point keeps its own bias, gains, read-out and phase entry. rho/phi[M:] are unused."""
    M = K // 2
    def local():
        r = 0.6 * torch.sigmoid(net.rho[:M]); rad = torch.tanh(r / 2) if GEO == 'hyp' else r; z = rad * torch.exp(1j * net.phi[:M])
        return torch.cat([z, z.conj()])
    net.local = local


def frames(depth, flip):
    """flip: (n,) 0/1, twist on the edge INTO node i (root 0). Returns frames and mirror parity per node.
    Mirrored subtree frame = F o C (C = conj); C o rot(a) o fwd(l) = rot(-a) o fwd(l) o C, so a node of odd parity builds its children with
    the sides swapped and its motif conjugated."""
    n = 2 ** (depth + 1) - 1; par = np.zeros(n, int); par[0] = flip[0]
    if GEO == 'hyp':
        R = [G.hyp_rot(ALPHA) @ G.hyp_fwd(ELL), G.hyp_rot(-ALPHA) @ G.hyp_fwd(ELL)]; F = [np.eye(2, dtype=complex)]
    else: F = [(0j, 0.0)]
    for i in range(n):
        for k in (0, 1):
            c = 2 * i + 1 + k
            if c >= n: continue
            side = k ^ par[i]
            if GEO == 'hyp': F.append(F[i] @ R[side])
            else: p, h = F[i]; hh = h + (1 if side == 0 else -1) * ALPHA; F.append((p + ELL * np.exp(1j * hh), hh))
            par[c] = par[i] ^ flip[c]
    return F, par


class Shape:
    """geometry of one twisted tree"""
    def __init__(self, depth, flip):
        F, par = frames(depth, flip); self.n = len(F); self.par = torch.tensor(par, dtype=torch.bool); self.depth = depth
        if GEO == 'hyp': self.M = torch.tensor(np.stack(F))
        else: self.p = torch.tensor(np.array([f[0] for f in F])); self.h = torch.tensor(np.array([f[1] for f in F]))

    def W(self, net):
        loc = net.local(); L = torch.where(self.par[:, None], loc.conj()[None], loc[None])            # (n, K)
        if GEO == 'hyp':
            a, b, c, d = (self.M[:, i, j, None] for i, j in ((0, 0), (0, 1), (1, 0), (1, 1))); P = ((a * L + b) / (c * L + d)).reshape(-1)
            D = 2 * torch.atanh(torch.clamp((P[:, None] - P[None]).abs() / (1 - P[:, None].conj() * P[None]).abs(), max=1 - 1e-12))
        else:
            P = (self.p[:, None] + L * torch.exp(1j * self.h[:, None])).reshape(-1); D = (P[:, None] - P[None]).abs()
        win = torch.clamp(1 - (D / REACH) ** 2, min=0) ** 2 * (1 - torch.eye(len(P)))
        W = (win[..., None] * torch.exp(-((D[..., None] - CEN) / BW) ** 2) * net.B).sum(-1)       # W[i, j]: what j sends to i
        if DIR:
            self.phi = drum(win.detach(), self.depth); dphi = self.phi[None, :] - self.phi[:, None]       # [i, j] = phi_j - phi_i
            W = W * (1 - DIR * torch.sigmoid(dphi / TAU))                                                # j -> i runs downhill when phi_j > phi_i
        return W


def drum(A, depth):
    """direction from the shape (LOG 20:36): first mode of the link Laplacian (links = the distance window, unsigned) with the leaf points,
    where the inputs enter, clamped at 0. Recomputed for every shape, so it follows the points as they train. Scaled to max 1."""
    N = A.shape[0]; inner = (2 ** depth - 1) * K; Lap = torch.diag(A.sum(1)) - A
    w, V = torch.linalg.eigh(Lap[:inner, :inner]); v = V[:, 0]; v = v * torch.sign(v.sum())
    phi = torch.zeros(N); phi[:inner] = v / v.abs().max(); return phi


def run(net, Ws, bits, depth, steps, noise=0.0, keep_h=None, h0=None):
    """Ws: (Pn, N, N); bits: (Pn, b, 2^depth). Returns read-outs (Pn, b, n) at the given settle counts. h0: starting activity (default 0)."""
    n = 2 ** (depth + 1) - 1; leaf = torch.zeros(n, dtype=torch.bool); leaf[2 ** depth - 1:] = True
    Pn, b = bits.shape[:2]; x = torch.zeros(Pn, b, n); x[:, :, leaf] = 2 * bits - 1
    drive = (x[..., None] * net.gin + (~leaf).double()[None, None, :, None] * net.gfree + net.bias).reshape(Pn, b, n * K)
    h = torch.zeros_like(drive) if h0 is None else h0.reshape(Pn, b, n * K); outs = {}
    for st in range(1, max(steps) + 1):
        h = (1 - A_UPD) * h + A_UPD * torch.tanh(net.A * h + torch.einsum('pbj,pij->pbi', h, Ws) + drive)
        if noise: h = h + noise * torch.randn_like(h)
        if st in steps:
            outs[st] = (h.reshape(Pn, b, n, K) * readw(net)).sum(-1) + net.c
            if keep_h is not None: keep_h.append(h.reshape(Pn, b, n, K))
    return [outs[s] for s in steps]


def phase_P(net):
    """the shared phase pattern: K numbers with rms 0.7, each within +-0.95 (owner 19:32: carry the bit as a phase, +P on / -P off)"""
    t = torch.tanh(net.p_raw); return torch.clamp(0.7 * t / t.pow(2).mean().sqrt().clamp(min=1e-6), -0.95, 0.95)


def add_phase(net, seed):
    g = torch.Generator().manual_seed(seed + 50)
    net.p_raw = torch.nn.Parameter(torch.randn(K, generator=g)); net.beta = torch.nn.Parameter(torch.tensor([2.0]))


def readw(net):
    if not PHASE: return net.ro
    P = phase_P(net); return net.beta.abs() * P / P.norm()     # answer = how far the node is in the + phase


def targets(bits, flip, depth):
    """bits (Pn, b, L), flip (Pn, n) -> node values (Pn, b, n): leaf = bit; node = OR over children of (child XOR twist on its edge)"""
    n = 2 ** (depth + 1) - 1; Pn, b = bits.shape[:2]; v = torch.zeros(Pn, b, n); v[:, :, 2 ** depth - 1:] = bits; f = flip[:, None, :].double()
    for i in range(2 ** depth - 2, -1, -1):
        c1, c2 = 2 * i + 1, 2 * i + 2; v[:, :, i] = torch.maximum((v[:, :, c1] - f[..., c1]).abs(), (v[:, :, c2] - f[..., c2]).abs())
    return v


def flips(rng, Pn, depth):
    n = 2 ** (depth + 1) - 1; f = rng.integers(0, 2, (Pn, n)); f[:, 0] = 0; return torch.tensor(f)


def balanced(rng, f, b, depth):
    """top-down inputs for twist patterns f (Pn, n): root value 50/50; an off node gets both effective inputs off, an on node one of
    (1,0), (0,1), (1,1) at equal odds; child value = effective input XOR its twist. With random twists every node is on half the time."""
    n = 2 ** (depth + 1) - 1; Pn = f.shape[0]; v = np.zeros((Pn, b, n), int); v[:, :, 0] = rng.integers(0, 2, (Pn, b)); fn = f.numpy()
    combos = np.array([[1, 0], [0, 1], [1, 1]])
    for i in range(2 ** depth - 1):
        e = combos[rng.integers(0, 3, (Pn, b))] * v[:, :, i, None]          # (Pn, b, 2): effective inputs, all 0 if the node is off
        v[:, :, 2 * i + 1] = e[..., 0] ^ fn[:, None, 2 * i + 1]; v[:, :, 2 * i + 2] = e[..., 1] ^ fn[:, None, 2 * i + 2]
    return torch.tensor(v[:, :, 2 ** depth - 1:], dtype=torch.float64)


def run_shapes(net, fl, bits, depth, steps, h0=None):
    """run pattern by pattern in chunks (depth 7: one W is 2040 x 2040)"""
    out = [[] for _ in steps]
    for p0 in range(0, len(fl), 4):
        Ws = torch.stack([Shape(depth, fl[p].numpy()).W(net) for p in range(p0, min(p0 + 4, len(fl)))])
        for k, o in enumerate(run(net, Ws, bits[p0:p0 + 4], depth, steps, h0=None if h0 is None else h0[p0:p0 + 4])): out[k].append(o)
    return [torch.cat(o) for o in out]


@torch.no_grad()
def evaluate(net, rng, Pn=20, b=10):
    res = {}
    for depth in (3, 4, 5, 6, 7):
        n = 2 ** (depth + 1) - 1; S = 6 * depth; lev = torch.tensor([int(math.floor(math.log2(i + 1))) for i in range(n)])
        f = flips(rng, Pn, depth); bits = torch.tensor(rng.integers(0, 2, (Pn, b, 2 ** depth)), dtype=torch.float64); y = targets(bits, f, depth)
        zero = torch.zeros_like(f); r = {}
        for key, fl, yy in (('twisted', f, y), ('blind', zero, y), ('plain', zero, targets(bits, zero, depth))):
            l1, l2 = run_shapes(net, fl, bits, depth, [S, S + 20]); p = (l1 > 0).double()
            r[key] = dict(all_nodes=float((p == yy).all(-1).double().mean()), node=float((p == yy).double().mean()), root=float((p[..., 0] == yy[..., 0]).double().mean()),
                          by_level=[float((p[..., lev == lv] == yy[..., lev == lv]).double().mean()) for lv in range(depth + 1)], stable=float(((l1 > 0) == (l2 > 0)).all(-1).double().mean()))
            if key == 'twisted': p_t = p
        # one edit: flip one random edge per pattern; the volume's change must equal the predicted change
        e = torch.tensor(rng.integers(1, n, Pn)); f2 = f.clone(); f2[torch.arange(Pn), e] ^= 1; y2 = targets(bits, f2, depth)
        p2 = (run_shapes(net, f2, bits, depth, [S])[0] > 0).double()
        ok = ((p2 != p_t) == (y2 != y)).all(-1) & (p_t == y).all(-1); base = (p_t == y).all(-1)
        r['one_edit'] = dict(follows=float(ok.double().sum() / max(base.double().sum(), 1)), changed_nodes=float((y2 != y).double().sum(-1).mean()))
        if PHASE:     # worst start (every node in the wrong phase): does it still come to rest at the right answer? (LOG 20:45)
            pw = (run_shapes(net, f, bits, depth, [S + 20], h0=(-(2 * y - 1))[..., None] * phase_P(net))[0] > 0).double()
            r['worst_start'] = dict(all_nodes=float((pw == y).all(-1).double().mean()), node=float((pw == y).double().mean()))
            print(f"{NAME} depth {depth}: from the worst start all {r['worst_start']['all_nodes']:.3f} nodes {r['worst_start']['node']:.3f}", flush=True)
        res[depth] = r
        print(f"{NAME} depth {depth} ({2 ** depth} bits): twisted all {r['twisted']['all_nodes']:.3f} nodes {r['twisted']['node']:.3f} root {r['twisted']['root']:.3f} | "
              f"blind all {r['blind']['all_nodes']:.3f} nodes {r['blind']['node']:.3f} | plain all {r['plain']['all_nodes']:.3f} | one edit follows {r['one_edit']['follows']:.2f} "
              f"| by level " + ' '.join(f'{v:.2f}' for v in r['twisted']['by_level']), flush=True)
    return res


if __name__ == '__main__':
    torch.manual_seed(SEED); rng = np.random.default_rng(SEED + 200); net = TV.Vol(SEED); D = 3; hist = []; t0 = time.time()
    if PHASE: add_phase(net, SEED)
    if PAIR: make_paired(net)
    opt = torch.optim.Adam(net.parameters(), lr=LR)
    for step in range(1, STEPS + 1):
        f = flips(rng, PAT, D); bits = balanced(rng, f, PER, D) if BAL else torch.tensor(rng.integers(0, 2, (PAT, PER, 2 ** D)), dtype=torch.float64)
        y = targets(bits, f, D); S = int(rng.integers(4 * D, 6 * D + 1))
        Ws = torch.stack([Shape(D, f[p].numpy()).W(net) for p in range(PAT)])
        hs = [] if PHASE else None
        l1, l2 = run(net, Ws, bits, D, [S, S + 8], noise=NOISE, keep_h=hs); loss = sum(torch.nn.functional.binary_cross_entropy_with_logits(l, y) for l in (l1, l2)) / 2
        if PHASE:     # every node (leaves too) at both settle counts: activity = +P if its value is on, -P if off
            tgt = (2 * y - 1)[..., None] * phase_P(net); loss = loss + PHASE * sum(((h - tgt) ** 2).mean() for h in hs) / 2
        if UNIQ:      # worst start: every node in the wrong phase; the right answer must still be where it comes to rest
            h0 = (-(2 * y - 1))[..., None] * phase_P(net).detach(); lw = run(net, Ws, bits, D, [S + 8], noise=NOISE, h0=h0)[0]
            loss = loss + UNIQ * torch.nn.functional.binary_cross_entropy_with_logits(lw, y)
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if step % 250 == 0 or step == 1:
            acc = float(((l1 > 0).double() == y).all(-1).double().mean()); hist.append(dict(step=step, loss=loss.item(), exact=acc))
            print(f'{NAME} step {step} loss {loss.item():.4f} all nodes {acc:.2f} {time.time() - t0:.0f}s', flush=True)
    ev = evaluate(net, np.random.default_rng(999))
    json.dump(dict(name=NAME, geo=GEO, alpha=ALPHA, seed=SEED, steps=STEPS, K=K, hist=hist, test=ev, minutes=(time.time() - t0) / 60), open(f'{HERE}/results/{NAME}.json', 'w'), indent=1)
    torch.save(dict(state=net.state_dict()), f'{HERE}/runs/{NAME}.pt')
