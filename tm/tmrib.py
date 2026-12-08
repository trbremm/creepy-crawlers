"""Turing machine from two separately trained ribbons (owner, 2026-12-08: a still tape in a memory ribbon and a navigating head that seeks and writes).
Same machine as tm.py (binary counter that halts on overflow). Nothing is reset between ticks and no read-out is fed back into its own volume.

TAPE RIBBON (PART=tape). An open point-cloud chain, one slice per cell (as tm.Vol: K points, D numbers, distance bands, no wires).
  in per slice: write enable e (0..1), write value (3: 0/1/blank).   out per slice: the stored symbol (3 logits).
  Job: hold every cell's symbol indefinitely; where e is on, take the new value. Trained alone, on random writes at random cells.
HEAD RIBBON (PART=head). A second chain of the same kind laid beside the tape, one slice per cell.
  in per slice: the symbol under it (3, from the tape), the clock (2 global numbers: ACT, MOVE), a set code (4, only while the machine is placed).
  out per slice: head code (4: none / C / R / H), write enable (1), write value (3).
  Job: carry one bump (the head, with its state) along the ribbon; in ACT, where the bump is, ask for the table's write; in MOVE, move the bump
  one slice (or stay) and change its state. Trained alone, against an ideal tape (exact symbols, blurred), with the symbol under the head
  switching to the written value at a random moment late in ACT (as the real tape will do).
JOIN. Slice t of the head and slice t of the tape are wired read-out to input both ways (probabilities, no cleaning). This is a per-slice
  wiring between two parallel ribbons, not the two-slice labelled port of ribbon/board.py.
A TICK = ACT (S steps) + MOVE (S steps). The clock is the only thing given from outside, the same to every slice.

  PART=tape|head SEED=1 python tmrib.py    -> runs/tmrib_<part>_s<seed>.pt, results/tmrib_<part>_s<seed>.json
  JOIN=1 TS=1 HS=1 python tmrib.py         -> results/tmrib_join_t<TS>_h<HS>.json  (counter runs, as tm.py EVAL, plus noise)
"""
import os, sys, json, time, math
import numpy as np, torch, torch.nn.functional as Fn
torch.set_num_threads(1)
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import tm
E = lambda k, d: type(d)(os.environ.get(k, d))
PART, SEED, STEPS, D, K = E('PART', 'tape'), E('SEED', 1), E('STEPS', 3000), 4, 16
S, ALPHA, BATCH, LR, TTRAIN, NOISE = 16, 0.5, 32, E('LR', 0.01), 12, 0.05
TICKS = [int(v) for v in os.environ.get('TICKS', '2,5').split(',')]   # ticks per head lesson (low, high+1)
REACH, BW, CEN = tm.REACH, tm.BW, tm.CEN
TAG = os.environ.get('TAG', ''); V2 = int(os.environ.get('V2', '0')); V3 = int(os.environ.get('V3', '0'))   # v3: the tape school's writer walks like a head, junk values elsewhere   # v2 (after the first join failed): writes held through ACT, tape takes short writes


class Rib(tm.Vol):
    """tm.Vol with its own numbers of inputs and outputs"""
    def __init__(self, seed, nin, nout):
        super().__init__(seed); g = torch.Generator().manual_seed(seed + 7)
        self.gin = torch.nn.Parameter(0.5 * torch.randn(K, D, nin, generator=g))
        self.ro = torch.nn.Parameter(0.5 * torch.randn(K, D, nout, generator=g) / math.sqrt(D)); self.c = torch.nn.Parameter(torch.zeros(nout))

    def drive(self, x):
        Bn, T, _ = x.shape; return (torch.einsum('btn,kdn->btkd', x, self.gin) + self.bias).reshape(Bn, T * K * D)

    def step(self, h, x, W, noise=0.0):
        hw = torch.sparse.mm(W, h.T).T if W.layout != torch.strided else h @ W.T
        h = (1 - ALPHA) * h + ALPHA * torch.tanh(hw + self.drive(x))
        return h + noise * torch.randn_like(h) if noise else h

    def out(self, h, T):
        return torch.einsum('btkd,kdn->btn', h.reshape(len(h), T, K, D), self.ro) + self.c


def tape_new(seed): return Rib(seed, 4, 3)
def head_new(seed): return Rib(seed, 9, 8)


def onehot(a, n): return Fn.one_hot(torch.as_tensor(a), n).float()


def blur(p, amt):
    if not amt: return p
    e = torch.rand(*p.shape[:-1], 1) * amt; return (1 - e) * p + e * torch.distributions.Dirichlet(torch.ones(p.shape[-1])).sample(p.shape[:-1])


def head_out(lg):
    """head read-out -> (head probs 4, write enable 1, write value probs 3)"""
    return lg[..., :4].softmax(-1), torch.sigmoid(lg[..., 4:5]), lg[..., 5:8].softmax(-1)


# ---------------------------------------------------------------- tape school
def train_tape():
    torch.manual_seed(SEED); g = np.random.default_rng(SEED + 100); net = tape_new(SEED); opt = torch.optim.Adam(net.parameters(), lr=LR)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, STEPS); T = TTRAIN; hist = []; t0 = time.time()
    for it in range(1, STEPS + 1):
        W = net.W(T); h = torch.zeros(BATCH, T * K * D); sym = tm.rng_choice(g, [0, 1, 2], [.4, .4, .2], (BATCH, T)); loss = 0; nloss = 0
        # placing: write every cell for one phase
        x = torch.cat([torch.ones(BATCH, T, 1), blur(onehot(sym, 3), .3)], -1)
        for k in range(S): h = net.step(h, x, W, NOISE)
        cell = g.integers(2, T - 2, size=BATCH)
        for ph in range(int(g.integers(8, 13)) if V3 else int(g.integers(4, 7))):          # phases: half write at one cell (an ACT), half hold (a MOVE)
            if ph % 2 == 0:
                if V3: cell = np.clip(cell + g.choice([-1, 0, 1], BATCH), 1, T - 2)          # v3: the writer walks like a head (next to, or on, the last cell)
                else: cell = g.integers(T, size=BATCH)
                val = tm.rng_choice(g, [0, 1, 2], [.4, .4, .2], BATCH)
                on = int(g.integers(0, S // 2)); amp = torch.tensor(g.uniform(.5, 1, BATCH)).float()
                off = on + int(g.integers(S // 4, S - on + 1)) if V2 else S                       # v2: the write lasts S/4 steps or more, may end early
                e = torch.zeros(BATCH, T, 1); e[torch.arange(BATCH), torch.as_tensor(cell), 0] = amp
                junk = (torch.distributions.Dirichlet(torch.ones(3)).sample((BATCH, T)) if V3 else torch.full((BATCH, T, 3), 1 / 3))   # v3: whatever the head says elsewhere
                x0 = torch.cat([(0.1 if V3 else 0.05) * torch.rand(BATCH, T, 1), junk], -1)
                vv = blur(onehot(np.broadcast_to(val[:, None], (BATCH, T)), 3), .3)
                if V3: m = torch.zeros(BATCH, T, 1); m[torch.arange(BATCH), torch.as_tensor(cell), 0] = 1; vv = m * vv + (1 - m) * junk
                x1 = torch.cat([torch.maximum(e, x0[..., :1]), vv], -1)
                for k in range(S): h = net.step(h, x1 if on <= k < off else x0, W, NOISE)
                sym = sym.copy(); sym[np.arange(BATCH), cell] = val
            else:
                junk = (torch.distributions.Dirichlet(torch.ones(3)).sample((BATCH, T)) if V3 else torch.full((BATCH, T, 3), 1 / 3))
                x0 = torch.cat([(0.1 if V3 else 0.05) * torch.rand(BATCH, T, 1), junk], -1)
                for k in range(S if V3 else int(g.integers(S, 2 * S + 1))): h = net.step(h, x0, W, NOISE)     # v3: one MOVE phase, as in the machine
            loss = loss + Fn.cross_entropy(net.out(h, T).reshape(-1, 3), torch.as_tensor(sym).reshape(-1)); nloss += 1
        loss = loss / nloss; opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step(); sched.step()
        if it % 250 == 0 or it == 1: hist.append(dict(step=it, loss=loss.item())); print(f'tape s{SEED} step {it} loss {loss.item():.4f} {time.time() - t0:.0f}s', flush=True)
    return net, hist, t0


@torch.no_grad()
def test_tape(net, T=32, writes=200, hold=1000):
    """writes at random cells (ACT + MOVE each), then a long hold with no input: share of cells right after each and at the end"""
    g = np.random.default_rng(5); B = 20; W = net.W(T); h = torch.zeros(B, T * K * D); sym = tm.rng_choice(g, [0, 1, 2], [.4, .4, .2], (B, T))
    x = torch.cat([torch.ones(B, T, 1), onehot(sym, 3)], -1)
    for k in range(S): h = net.step(h, x, W)
    idle = torch.cat([torch.zeros(B, T, 1), torch.full((B, T, 3), 1 / 3)], -1); wrong = 0
    for w in range(writes):
        cell = g.integers(T, size=B); val = tm.rng_choice(g, [0, 1, 2], [.4, .4, .2], B)
        e = torch.zeros(B, T, 1); e[torch.arange(B), torch.as_tensor(cell), 0] = 1
        x = torch.cat([e, onehot(np.broadcast_to(val[:, None], (B, T)), 3)], -1)
        for k in range(S): h = net.step(h, x, W)
        for k in range(S): h = net.step(h, idle, W)
        sym = sym.copy(); sym[np.arange(B), cell] = val; wrong += int((net.out(h, T).argmax(-1).numpy() != sym).sum())
    for k in range(hold * S): h = net.step(h, idle, W)
    end = float((net.out(h, T).argmax(-1).numpy() == sym).mean())
    return dict(T=T, writes=writes, cell_errors_during_writes=wrong, cells_checked=writes * B * T, right_after_hold=end, hold_steps=hold * S)


# ---------------------------------------------------------------- head school
def head_inputs(sym_p, phase, setc):
    B, T, _ = sym_p.shape; clk = torch.zeros(B, T, 2); clk[..., phase] = 1
    return torch.cat([sym_p, clk, setc], -1)


def train_head():
    torch.manual_seed(SEED); g = np.random.default_rng(SEED + 100); net = head_new(SEED)
    if os.environ.get('INIT'): net.load_state_dict(torch.load(f'{HERE}/runs/{os.environ["INIT"]}.pt')['state']); g = np.random.default_rng(SEED + 200)   # fine-tune a trained head
    opt = torch.optim.Adam(net.parameters(), lr=LR)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, STEPS); T = TTRAIN; hist = []; t0 = time.time(); B = BATCH
    nos = torch.zeros(B, T, 4)
    for it in range(1, STEPS + 1):
        W = net.W(T); h = torch.zeros(B, T * K * D); sym, head = tm.batch(g, B, T)
        for b in range(B):                                   # every tape has a head here
            if not head[b].any(): t = int(g.integers(1, T - 1)); head[b, t] = tm.HR if sym[b, t] != 2 else tm.HH
        loss = 0; nl = 0; alive = torch.ones(B)
        # placing: one MOVE phase with the set code on
        st = onehot(head, 4)
        for k in range(S): h = net.step(h, head_inputs(blur(onehot(sym, 3), .3), 1, st), W, NOISE)
        bce = lambda p, y: Fn.binary_cross_entropy(p.clamp(1e-6, 1 - 1e-6), y, reduction='none').mean(-1)
        for tick in range(int(g.integers(*TICKS))):
            ns, nh = tm.tm_step(sym, head); sw = int(g.integers(S // 2, S))          # ACT: the tape takes the write at step sw
            at = torch.as_tensor(head > 0).float(); l_act = 0; nact = 0; l_off = 0; noff = 0
            for k in range(S):
                cur = ns if k >= sw else sym; h = net.step(h, head_inputs(blur(onehot(cur, 3), .3), 0, nos), W, NOISE)
                if k == S - 1 or (V2 and k >= S // 4):                                    # v2: the request is scored from step S/4 to the end of ACT
                    pH, pe, pv = head_out(net.out(h, T)); lv = -(torch.log(pv + 1e-6) * onehot(ns, 3)).sum(-1)   # write value, at the head only
                    l_act = l_act + bce(pe[..., 0], at) + (lv * at).sum(-1) / at.sum(-1).clamp(min=1); nact += 1
            for k in range(S):
                h = net.step(h, head_inputs(blur(onehot(ns, 3), .3), 1, nos), W, NOISE)
                if V2 and 2 <= k < S - 1: l_off = l_off + bce(head_out(net.out(h, T))[1][..., 0], torch.zeros(B, T)); noff += 1   # v2: no write during MOVE
            l_act = l_act / nact + (l_off / noff if noff else 0)
            lg = net.out(h, T); pH, pe, pv = head_out(lg)
            l_mov = Fn.cross_entropy(lg[..., :4].reshape(-1, 4), torch.as_tensor(nh).reshape(-1), reduction='none').reshape(B, T).mean(-1) + bce(pe[..., 0], torch.zeros(B, T))
            loss = loss + ((l_act + l_mov) * alive).sum() / alive.sum().clamp(min=1); nl += 1
            sym, head = ns, nh
            pos = [np.nonzero(head[b])[0] for b in range(B)]
            alive = alive * torch.tensor([float(len(p) == 1 and 0 < p[0] < T - 1) for p in pos])   # a head at the tape's end leaves the lesson
        loss = loss / nl; opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step(); sched.step()
        if it % 250 == 0 or it == 1: hist.append(dict(step=it, loss=loss.item())); print(f'head s{SEED} step {it} loss {loss.item():.4f} {time.time() - t0:.0f}s', flush=True)
    return net, hist, t0


# ---------------------------------------------------------------- the joined machine
@torch.no_grad()
def run_join(tape, head, n, ticks, eps=0.0, sigma=0.0, record=None):
    """counter tape of n bits; returns first wrong tick (tape symbols or head code, most likely values, end of MOVE) and halting"""
    sym, hd = tm.counter_start(n)
    sym = np.pad(sym, ((0, 0), (1, 1)), constant_values=tm.BLK); hd = np.pad(hd, ((0, 0), (1, 1)))   # one spare blank cell at each end: the head
    T = n + 4; Wt, Wh = tape.W(T), head.W(T)                                                            # was trained away from the ribbon's ends
    if T > 24: Wt, Wh = Wt.to_sparse_csr(), Wh.to_sparse_csr()
    ht, hh = torch.zeros(1, T * K * D), torch.zeros(1, T * K * D); idle_set = torch.zeros(1, T, 4)
    x = torch.cat([torch.ones(1, T, 1), onehot(sym, 3)], -1)
    for k in range(S): ht = tape.step(ht, x, Wt)                                # place the tape
    tp = tape.out(ht, T).softmax(-1)
    for k in range(S): hh = head.step(hh, head_inputs(tp, 1, onehot(hd, 4)), Wh)  # place the head
    es, eh = sym, hd; first_err = halt_true = halt_vol = None; margin = 1.0; bad = None
    for tick in range(1, ticks + 1):
        es, eh = tm.tm_step(es, eh)
        for phase in (0, 1):
            for k in range(S):
                tp = tape.out(ht, T).softmax(-1); pH, pe, pv = head_out(head.out(hh, T))
                if eps: tp, pe, pv = blur(tp, eps), (1 - eps) * pe + eps * torch.rand_like(pe), blur(pv, eps)
                hh = head.step(hh, head_inputs(tp, phase, idle_set), Wh, sigma)
                ht = tape.step(ht, torch.cat([pe, pv], -1), Wt, sigma)
        ts = tape.out(ht, T).argmax(-1).numpy(); hc = head.out(hh, T)[..., :4].argmax(-1).numpy()
        if record is not None: record.append((tape.out(ht, T).softmax(-1)[0].numpy().round(3).tolist(), head_out(head.out(hh, T))[0][0].numpy().round(3).tolist()))
        p = tape.out(ht, T).softmax(-1).max(-1).values.min().item(); margin = min(margin, p)
        if halt_true is None and (eh == tm.HH).any(): halt_true = tick
        if halt_vol is None and (hc == tm.HH).any(): halt_vol = tick
        if first_err is None and not ((ts == es).all() and (hc == eh).all()):
            first_err = tick; hp = int(np.nonzero(eh[0])[0][0]) if eh.any() else -1
            bad = dict(tape_cells=(np.nonzero(ts[0] != es[0])[0] - hp).tolist(), head_cells=(np.nonzero(hc[0] != eh[0])[0] - hp).tolist()); break
    return dict(n=n, ticks=tick, first_err=first_err, where_from_head=bad, halt_true=halt_true, halt_vol=halt_vol, min_tape_conf=margin, eps=eps, sigma=sigma)


def load(part, s):
    net = tape_new(s) if part == 'tape' else head_new(s); net.load_state_dict(torch.load(f'{HERE}/runs/tmrib_{part}_s{s}{TAG}.pt')['state']); return net


if __name__ == '__main__':
    os.makedirs(f'{HERE}/runs', exist_ok=True); os.makedirs(f'{HERE}/results', exist_ok=True)
    if os.environ.get('JOIN'):
        TS, HS = int(os.environ.get('TS', 1)), int(os.environ.get('HS', 1)); tape, head = load('tape', TS), load('head', HS); out = []
        plan = [(n, t, 0, 0) for n, t in [(4, 300), (6, 400), (8, 1200)]] + ([(12, 16500), (32, 3000), (64, 1000)] and [(n, t, 0, 0) for n, t in ((12, 16500), (32, 3000), (64, 1000))] if os.environ.get('LONG') else [(32, 1000, 0, 0)])
        plan += [(8, 1200, 0, .1), (8, 1200, .3, 0), (8, 1200, 0, .2)]
        for n, t, eps, sig in plan:
            torch.manual_seed(1000); t0 = time.time(); r = run_join(tape, head, n, t, eps, sig); r['sec'] = time.time() - t0; out.append(r)
            print(f'join t{TS} h{HS} n={n} eps={eps} sigma={sig}: first wrong tick {r["first_err"]} of {r["ticks"]}, halt true/vol {r["halt_true"]}/{r["halt_vol"]}, '
                  f'min tape conf {r["min_tape_conf"]:.3f} ({r["sec"]:.0f}s)', flush=True)
        json.dump(out, open(f'{HERE}/results/tmrib_join_t{TS}_h{HS}{TAG}{"_long" if os.environ.get("LONG") else ""}.json', 'w'), indent=1)
    else:
        net, hist, t0 = train_tape() if PART == 'tape' else train_head(); res = {}
        torch.save(dict(state=net.state_dict()), f'{HERE}/runs/tmrib_{PART}_s{SEED}{TAG}.pt')
        if PART == 'tape':
            for T in (12, 32): res[T] = test_tape(net, T); print(f'tape s{SEED} test {res[T]}', flush=True)
        json.dump(dict(part=PART, seed=SEED, steps=STEPS, hist=hist, test=res, minutes=(time.time() - t0) / 60), open(f'{HERE}/results/tmrib_{PART}_s{SEED}{TAG}.json', 'w'), indent=1)
