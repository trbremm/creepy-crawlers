"""An imprecise Turing machine built from a volume (owner, 2026-12-08: "I like the idea of an imprecise Turing machine").

MACHINE (a binary counter that halts on overflow). Symbols 0, 1, B (blank). Head states C (carry), R (return), H (halted).
    C,1 -> write 0, move left,  C        R,0 -> 0, right, R        H,x -> x, stay, H
    C,0 -> write 1, move right, R        R,1 -> 1, right, R
    C,B -> write B, stay,       H        R,B -> B, left,  C
Tape: B [n zeros] B, head on the last bit (the lowest) in state C. It counts 0, 1, 2, ... 2^n - 1 and halts when the carry runs off the top.

VOLUME. An open chain of slices, one slice per tape cell plus one clamped blank cell at each end. Every slice is the same motif of K points
(positions learned, as ribbon/wave2.py): no wires; what point j sends to point i is sum_k band_k(d_ij) (B_k + G_k dz/d) h_j with D numbers per
point, B_k, G_k D x D matrices shared by the volume. One shared local rule everywhere.
A TICK: each cell's code (7 numbers: symbol 0/1/B, head none/C/R/H) drives its slice; the volume settles S steps from rest; the read-out of
each slice gives the next code (two softmax groups). The next tick is driven by that read-out:
    soft   = the probabilities themselves (the IMPRECISE machine: nothing is cleaned between ticks)
    clean  = argmax, one-hot (the precise control)
The volume is only ever trained on single ticks (or a few unrolled ticks) of random local configurations on 12-cell tapes; the whole machine
is the composition of that one local part over space and time. Tested on tapes of 8 to 64 bits and thousands of ticks.

  ARM=a|b|c SEED=1 python tm.py           -> runs/tm_<arm>_s<seed>.pt, results/tm_<arm>_s<seed>.json
     a: clean one-hot inputs, one tick.  b: blurred inputs + neuron noise, two settle counts.  c: b + 3 ticks unrolled on its own soft output.
  EVAL=1 ARM=.. SEED=.. python tm.py      -> results/tm_eval_<arm>_s<seed>.json (counter runs at several tape lengths, soft and clean)
"""
import os, sys, json, time, math
import numpy as np, torch, torch.nn.functional as Fn
torch.set_num_threads(1)
HERE = os.path.dirname(os.path.abspath(__file__))
E = lambda k, d: type(d)(os.environ.get(k, d))
ARM, SEED, STEPS, D, K = E('ARM', 'b'), E('SEED', 1), E('STEPS', 3000), E('D', 4), 16
S0, REACH, ALPHA, BW, BATCH, LR, TTRAIN = 16, 1.6, 0.5, 0.3, 64, 0.01, 12
CEN = torch.tensor([0.0, 0.4, 0.8, 1.2]); NIN = 7; NAME = f'tm_{ARM}_s{SEED}' + os.environ.get('TAG', '')
SYM0, SYM1, BLK, NOH, HC, HR, HH = 0, 1, 2, 0, 1, 2, 3   # symbol index; head index (0 = no head)
L, STAY, RGT = -1, 0, 1
TABLE = {(HC, SYM1): (SYM0, L, HC), (HC, SYM0): (SYM1, RGT, HR), (HC, BLK): (BLK, STAY, HH),
         (HR, SYM0): (SYM0, RGT, HR), (HR, SYM1): (SYM1, RGT, HR), (HR, BLK): (BLK, L, HC),
         (HH, SYM0): (SYM0, STAY, HH), (HH, SYM1): (SYM1, STAY, HH), (HH, BLK): (BLK, STAY, HH)}


def tm_step(sym, head):
    """exact machine on integer arrays sym [B, T], head [B, T] (0 = none). Heads that would leave the tape vanish (never happens on real tapes)."""
    ns, nh = sym.copy(), np.zeros_like(head); B, T = sym.shape
    for b, t in zip(*np.nonzero(head)):
        w, mv, st = TABLE[(head[b, t], sym[b, t])]; ns[b, t] = w; u = t + mv
        if 0 <= u < T: nh[b, u] = st
    return ns, nh


def code(sym, head):
    return torch.cat([Fn.one_hot(torch.as_tensor(sym), 3), Fn.one_hot(torch.as_tensor(head), 4)], -1).float()


class Vol(torch.nn.Module):
    def __init__(self, seed):
        super().__init__(); g = torch.Generator().manual_seed(seed); u = torch.rand(K, 3, generator=g)
        r = torch.sqrt(u[:, 0]).clamp(0.05, 0.95); self.r_raw = torch.nn.Parameter(torch.log(r / (1 - r)))
        self.th = torch.nn.Parameter(2 * math.pi * u[:, 1]); z = u[:, 2].clamp(0.02, 0.98); self.z_raw = torch.nn.Parameter(torch.log(z / (1 - z)))
        s = 0.3 / math.sqrt(D)
        self.B = torch.nn.Parameter(s * torch.randn(4, D, D, generator=g)); self.G = torch.nn.Parameter(s * torch.randn(4, D, D, generator=g))
        self.A = torch.nn.Parameter(s * torch.randn(D, D, generator=g))
        self.bias = torch.nn.Parameter(0.1 * torch.randn(K, D, generator=g)); self.gin = torch.nn.Parameter(0.5 * torch.randn(K, D, NIN, generator=g))
        self.ro = torch.nn.Parameter(0.5 * torch.randn(K, D, NIN, generator=g) / math.sqrt(D)); self.c = torch.nn.Parameter(torch.zeros(NIN))

    def W(self, T):
        """one (N*D x N*D) link matrix for a chain of T slices (open ends)"""
        r = torch.sigmoid(self.r_raw); z = torch.sigmoid(self.z_raw); N = T * K
        s = (torch.arange(T, dtype=torch.float32)[:, None] + z).reshape(-1); a = (r * torch.cos(self.th)).repeat(T); b = (r * torch.sin(self.th)).repeat(T)
        si = torch.arange(N) // K; off = torch.arange(-2, 3); sj = si[:, None] + off[None]; keep = (sj >= 0) & (sj < T); sj = sj.clamp(0, T - 1)
        I = torch.arange(N)[:, None, None].expand(N, 5, K); J = (sj[:, :, None] * K + torch.arange(K)).expand(N, 5, K)
        m = keep[:, :, None].expand(N, 5, K); I, J = I[m], J[m]; m = I != J; I, J = I[m], J[m]
        dz = s[J] - s[I]; d = torch.sqrt((a[J] - a[I]) ** 2 + (b[J] - b[I]) ** 2 + dz ** 2 + 1e-9)
        win = torch.clamp(1 - (d / REACH) ** 2, min=0) ** 2; bd = win[:, None] * torch.exp(-((d[:, None] - CEN) / BW) ** 2)   # (E, 4)
        M = torch.einsum('ek,kxy->exy', bd, self.B) + torch.einsum('ek,kxy->exy', bd * (dz / d)[:, None], self.G)          # (E, D, D)
        Wd = torch.zeros(N, N, D, D).index_put((I, J), M)
        return Wd.permute(0, 2, 1, 3).reshape(N * D, N * D) + torch.block_diag(*[self.A] * N)

    def tick(self, x, W, S, noise=0.0, extra=None):
        """x [B, T, 7] cell codes (pads included). Returns logits [B, T, 7] after S steps (and after S + extra if given)."""
        Bn, T, _ = x.shape; N = T * K
        drive = (torch.einsum('btn,kdn->btkd', x, self.gin) + self.bias).reshape(Bn, N * D)
        h = torch.zeros_like(drive); outs = []
        for k in range(1, S + (extra or 0) + 1):
            hw = torch.sparse.mm(W, h.T).T if W.layout != torch.strided else h @ W.T
            h = (1 - ALPHA) * h + ALPHA * torch.tanh(hw + drive)
            if noise: h = h + noise * torch.randn_like(h)
            if k == S or (extra and k == S + extra):
                outs.append(torch.einsum('btkd,kdn->btn', h.reshape(Bn, T, K, D), self.ro) + self.c)
        return outs


def soft(lg):
    return torch.cat([lg[..., :3].softmax(-1), lg[..., 3:].softmax(-1)], -1)


def clean(lg):
    return code(lg[..., :3].argmax(-1), lg[..., 3:].argmax(-1))


def pad(x):
    """add a clamped blank cell with no head at each end"""
    p = code(np.full((x.shape[0], 1), BLK), np.zeros((x.shape[0], 1), int)); return torch.cat([p, x, p], 1)


def batch(g, Bn, T):
    """random tapes: symbols iid (B rarer), one head (or none, 10%) at a random cell in a random state; moves never leave the tape."""
    sym = rng_choice(g, [SYM0, SYM1, BLK], [0.4, 0.4, 0.2], (Bn, T)); head = np.zeros((Bn, T), int)
    for b in range(Bn):
        if g.random() < 0.1: continue
        while True:
            t = g.integers(T); st = g.choice([HC, HR, HH]); mv = TABLE[(st, sym[b, t])][1]
            if 0 <= t + mv < T: head[b, t] = st; break
    return sym, head


def rng_choice(g, vals, p, shape):
    return np.array(vals)[g.choice(len(vals), size=shape, p=p)]


def blur(x, g, amt):
    """mix each code group with a random distribution (amount up to amt per cell): soft inputs like the machine's own"""
    Bn, T, _ = x.shape; e = torch.rand(Bn, T, 1) * amt
    r1 = torch.distributions.Dirichlet(torch.ones(3)).sample((Bn, T)); r2 = torch.distributions.Dirichlet(torch.ones(4)).sample((Bn, T))
    return torch.cat([(1 - e) * x[..., :3] + e * r1, (1 - e) * x[..., 3:] + e * r2], -1)


def ce(lg, sym, head):
    return Fn.cross_entropy(lg[..., :3].reshape(-1, 3), torch.as_tensor(sym).reshape(-1)) + Fn.cross_entropy(lg[..., 3:].reshape(-1, 4), torch.as_tensor(head).reshape(-1))


def train():
    torch.manual_seed(SEED); g = np.random.default_rng(SEED + 100); net = Vol(SEED); opt = torch.optim.Adam(net.parameters(), lr=LR)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, STEPS); hist = []; t0 = time.time(); T = TTRAIN
    noisy = ARM in ('b', 'c'); unroll = 3 if ARM == 'c' else 1
    for step in range(1, STEPS + 1):
        W = net.W(T + 2); sym, head = batch(g, BATCH, T); x = code(sym, head)
        if noisy: x = blur(x, torch, 0.3)
        S = int(g.integers(S0, S0 + 9)) if noisy else S0; loss = 0
        for u in range(unroll):
            sym, head = tm_step(sym, head); outs = net.tick(pad(x), W, S, noise=0.05 if noisy else 0, extra=8 if noisy else None)
            loss = loss + sum(ce(o[:, 1:-1], sym, head) for o in outs) / len(outs); x = soft(outs[0][:, 1:-1])
        loss = loss / unroll
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step(); sched.step()
        if step % 250 == 0 or step == 1:
            hist.append(dict(step=step, loss=loss.item())); print(f'{NAME} step {step} loss {loss.item():.4f} {time.time() - t0:.0f}s', flush=True)
    acc = one_tick_acc(net)
    print(f'{NAME} one-tick exact tapes (12 cells, clean inputs, S={S0}): {acc:.4f}', flush=True)
    os.makedirs(f'{HERE}/runs', exist_ok=True); os.makedirs(f'{HERE}/results', exist_ok=True)
    torch.save(dict(state=net.state_dict(), arm=ARM, seed=SEED, D=D), f'{HERE}/runs/{NAME}.pt')
    json.dump(dict(name=NAME, arm=ARM, seed=SEED, steps=STEPS, D=D, hist=hist, one_tick_exact=acc, minutes=(time.time() - t0) / 60,
                   params=sum(p.numel() for p in net.parameters())), open(f'{HERE}/results/{NAME}.json', 'w'), indent=1)


@torch.no_grad()
def one_tick_acc(net, n=1000, T=TTRAIN):
    g = np.random.default_rng(12345); sym, head = batch(g, n, T); ns, nh = tm_step(sym, head)
    lg = net.tick(pad(code(sym, head)), net.W(T + 2), S0)[0][:, 1:-1]
    ok = (lg[..., :3].argmax(-1).numpy() == ns) & (lg[..., 3:].argmax(-1).numpy() == nh); return float(ok.all(1).mean())


def counter_start(n):
    sym = np.array([[BLK] + [SYM0] * n + [BLK]]); head = np.zeros_like(sym); head[0, n] = HC; return sym, head


def value(sym):
    bits = sym[0, 1:-1]; return int(''.join('1' if b == SYM1 else '0' for b in bits), 2) if all(b in (SYM0, SYM1) for b in bits) else -1


@torch.no_grad()
def run_counter(net, n, ticks, mode, Wcache={}, eps=0.0, sigma=0.0, gen=None):
    """run the volume machine and the exact machine side by side. Returns first tick with any wrong cell (argmax read), the exact count
    reached by then, blur stats, and halting."""
    sym, head = counter_start(n); T = n + 2; key = (id(net), T)
    if key not in Wcache: Wcache[key] = net.W(T + 2) if T <= 24 else net.W(T + 2).to_sparse_csr()
    W = Wcache[key]; x = code(sym, head)[None][0] if False else code(sym, head); first_err = None; blur_max = 0.0; blur_log = []
    halt_true = None; halt_vol = None; es, eh = sym, head
    for k in range(1, ticks + 1):
        es, eh = tm_step(es, eh)
        if eps: x = (1 - eps) * x + eps * torch.cat([torch.distributions.Dirichlet(torch.ones(3)).sample(x.shape[:2]), torch.distributions.Dirichlet(torch.ones(4)).sample(x.shape[:2])], -1)
        lg = net.tick(pad(x), W, S0, noise=sigma)[0][:, 1:-1]; x = soft(lg) if mode == 'soft' else clean(lg)
        vs, vh = lg[..., :3].argmax(-1).numpy(), lg[..., 3:].argmax(-1).numpy()
        conf = torch.minimum(x[..., :3].max(-1).values, x[..., 3:].max(-1).values) if mode == 'soft' else torch.ones(1)
        bl = float(1 - conf.min()); blur_max = max(blur_max, bl)
        if k in (1, 10, 100, 1000, 10000, 100000): blur_log.append((k, bl))
        if halt_true is None and (eh == HH).any(): halt_true = k
        if halt_vol is None and (vh == HH).any(): halt_vol = k
        if first_err is None and not ((vs == es).all() and (vh == eh).all()):
            first_err = k
            break
    return dict(n=n, mode=mode, ticks=k, first_err=first_err, count_at_stop=value(es), blur_max=blur_max, blur_log=blur_log,
                halt_true=halt_true, halt_vol=halt_vol)


def evaluate():
    net = Vol(SEED); net.load_state_dict(torch.load(f'{HERE}/runs/{NAME}.pt')['state']); out = []
    cases = [(n, int(os.environ.get('TICKS', 20000))) for n in (4, 6, 8, 12, 16, 32, 64)]
    for n, ticks in cases:
        for mode in ('soft', 'clean'):
            t0 = time.time(); r = run_counter(net, n, ticks, mode); r['sec'] = time.time() - t0; out.append(r)
            print(f'{NAME} n={n:3d} {mode:5s}: first wrong tick {r["first_err"]} of {r["ticks"]}, count {r["count_at_stop"]}, '
                  f'max blur {r["blur_max"]:.3f}, halt true/vol {r["halt_true"]}/{r["halt_vol"]} ({r["sec"]:.0f}s)', flush=True)
    json.dump(out, open(f'{HERE}/results/tm_eval_{ARM}_s{SEED}{os.environ.get("TAG", "")}.json', 'w'), indent=1)


def sweep():
    """imprecision dial: every tick, every cell's code is mixed with a random distribution by eps (tape noise), and the neurons get noise
    sigma while settling. Soft feedback. First wrong tick (most likely value of any cell differs from the exact machine), 3 noise seeds."""
    net = Vol(SEED); net.load_state_dict(torch.load(f'{HERE}/runs/{NAME}.pt')['state']); out = []; ticks = int(os.environ.get('TICKS', 5000))
    for n in (8, 32):
        for eps, sigma in ((0.3, 0), (0.5, 0), (0.6, 0), (0.7, 0), (0, 0.1), (0, 0.2), (0, 0.3), (0.5, 0.2)):
            fe = []
            for rep in range(3):
                torch.manual_seed(1000 + rep); r = run_counter(net, n, ticks, 'soft', eps=eps, sigma=sigma); fe.append(r['first_err'])
            out.append(dict(n=n, eps=eps, sigma=sigma, first_err=fe, ticks=ticks))
            print(f'{NAME} sweep n={n} eps={eps} sigma={sigma}: first wrong tick {fe} (of {ticks})', flush=True)
    json.dump(out, open(f'{HERE}/results/tm_sweep_{ARM}_s{SEED}{os.environ.get("TAG", "")}.json', 'w'), indent=1)


if __name__ == '__main__':
    sweep() if os.environ.get('SWEEP') else evaluate() if os.environ.get('EVAL') else train()
