"""Reach, feel, grab as one trained volume (owner 2026-12-06: "I want the glue layer to also be trained ... Scaffolding is fine";
"Use all of our learned lessons, eigen dials, scaling, layering etc"; "Volume topology too, a la fruit fly").

The hand-written scaffold (tentrfg.Switch: planned-pose reach, latch on touch, wrap reflex) is the teacher. The student is one
volume of shared segment cells with no hand-written rule inside:
  - one GRU cell per segment, the same weights everywhere (the shared local rule);
  - neighbour links: M numbers up and M down the arm each tick;
  - layering: a hub per 4 segments (each cell writes NHUB numbers, the hub averages its 4 and sends the mean back);
  - broadcast transmitters: NTR numbers averaged over the whole arm and sent to every cell (the superbug lesson);
  - a few long-range links (fruit-fly small world): only every 4th segment has one, to the segment half an arm away, with a
    learned gate that starts closed;
  - an eigen dial: one learned direction e in the hidden state (the 'curl' direction) whose component is scaled by
    1 + tanh(w . [transmitters, segment length]) every tick, so the glue can turn the curl up or down for the arm's size.
Each cell senses its own joint (6), its 16 skin pressure points, where the object is seen in its own frame (2), its segment
length, its depth and its distance to the tip (3) and a clock (1).

Training follows the lessons: copy first (behaviour cloning with DAgger rounds, the teacher labels the states the student
visits), then evolution strategies on the glue only (hubs, transmitters, long links, dial) with the teacher gone; train on 12
and 16 segments, test on 24.
  python tentglue.py bc SEED      -> runs/tglue_bc_{SEED}.pt, results/feel/glue_bc_{SEED}.json
  python tentglue.py eval SEED    -> results/feel/glue_eval_{SEED}{TAG}.json
  python tentglue.py es SEED      -> runs/tglue_es_{SEED}.pt, results/feel/glue_es_{SEED}.json
"""
import os, sys, json, time
os.environ.setdefault('OMP_NUM_THREADS', '1')
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import tentrfg as R   # first: it imports tentfeel first, which sets the arm's env defaults
import numpy as np
import torch, torch.nn as nn
F, tt, C = R.F, R.tt, R.C
E = os.environ.get
OUT, DTT, TICK = R.OUT, R.DTT, R.TICK
H, M, NHUB, NTR, NL, HUBG = int(E('GH', '32')), 4, 4, 4, 4, 4
ABL = set(filter(None, E('ABL', '').split(',')))   # lesions at run time (topology test): hub, ll, tr, dial; empty = none
NX = 6 + 16 + 2 + 3 + 1


def feats(W, own, P, t):
    """(n, NX) per-segment inputs"""
    n = W.n; SL = tt.LENGTH / n; d = P[1:] - P[:-1]; u = d / np.linalg.norm(d, axis=1, keepdims=True); w = np.stack([-u[:, 1], u[:, 0]], 1)
    rel = W.obj_xz()[None] - P[:-1]; eye = np.clip(np.stack([(rel * u).sum(1), (rel * w).sum(1)], 1) / 0.5, -3, 3)
    k = np.arange(n); cue = np.stack([np.full(n, SL / 0.2), k * SL / tt.LENGTH, (n - k) * SL / tt.LENGTH], 1)
    clock = np.full((n, 1), min(t * DTT / 3.0, 1.0))
    T = W.T; k_ = -T.m.actuator_gainprm[:n, 1]; own = own.copy(); own[:, 5] = (T.d.qfrc_bias[:n] + T.m.jnt_stiffness[:n] * T.d.qpos[:n]) / (k_ * tt.MUSCTH)   # load sense (tendon organ): the joint's load in muscle units
    return np.concatenate([own, W.skin(P) / 3.0, eye, cue, clock], 1).astype(np.float32)


class Vol(nn.Module):
    def __init__(self):
        super().__init__()
        self.cell = nn.GRUCell(NX + 2 * M + NHUB + NTR + NL, H)
        self.out = nn.Linear(H, 1 + 2 * M); self.hub = nn.Linear(H, NHUB); self.tr = nn.Linear(H, NTR); self.ll = nn.Linear(H, NL)
        self.llgate = nn.Parameter(torch.tensor(-3.0))   # long links start (almost) closed
        self.e = nn.Parameter(torch.randn(H) / H ** 0.5); self.dial = nn.Linear(NTR + 1, 1); nn.init.zeros_(self.dial.weight); nn.init.zeros_(self.dial.bias)

    def glue_params(self): return [*self.hub.parameters(), *self.tr.parameters(), *self.ll.parameters(), self.llgate, self.e, *self.dial.parameters()]

    def init(self, B, n): z = lambda *s: torch.zeros(*s); return dict(h=z(B, n, H), up=z(B, n, M), dn=z(B, n, M), hub=z(B, n, NHUB), tr=z(B, NTR), ll=z(B, n, NL))

    def forward(self, x, s):
        """x (B, n, NX); s the state from the last tick -> activations (B, n, 2), new state"""
        B, n, _ = x.shape; z = torch.zeros(B, 1, M)
        from_above = torch.cat([z, s['dn'][:, :-1]], 1); from_below = torch.cat([s['up'][:, 1:], z], 1)
        inp = torch.cat([x, from_above, from_below, s['hub'], s['tr'][:, None].expand(B, n, NTR), s['ll']], 2)
        h = self.cell(inp.reshape(B * n, -1), s['h'].reshape(B * n, H)).reshape(B, n, H)
        e = self.e / self.e.norm(); dial = 1 + torch.tanh(self.dial(torch.cat([s['tr'], x[:, 0, 24:25]], 1)))   # (B, 1): transmitters + segment length
        if 'dial' in ABL: dial = torch.ones_like(dial)
        h = h + (dial[:, :, None] - 1) * (h @ e)[:, :, None] * e
        o = self.out(h); dd = torch.tanh(o[..., :1]); act = torch.cat([(1 + dd) / 2, (1 - dd) / 2], 2); up, dn = torch.tanh(o[..., 1:1 + M]), torch.tanh(o[..., 1 + M:])
        hb = torch.tanh(self.hub(h)).reshape(B, n // HUBG, HUBG, NHUB).mean(2, keepdim=True).expand(B, n // HUBG, HUBG, NHUB).reshape(B, n, NHUB)
        tr = torch.tanh(self.tr(h)).mean(1)
        lo = torch.tanh(self.ll(h)); has = torch.zeros(1, n, 1); has[0, ::HUBG] = 1.0; partner = (torch.arange(n) + n // 2) % n
        ll = torch.sigmoid(self.llgate) * has * lo[:, partner] * has[:, partner]
        if 'hub' in ABL: hb = torch.zeros_like(hb)
        if 'tr' in ABL: tr = torch.zeros_like(tr)
        if 'll' in ABL: ll = torch.zeros_like(ll)
        return act, dict(h=h, up=up, dn=dn, hub=hb, tr=tr, ll=ll)


class Student:
    def __init__(self, net, n): self.net, self.s = net, net.init(1, n)

    def __call__(self, W, own, P, t):
        x = torch.from_numpy(feats(W, own, P, t))[None]
        with torch.no_grad(): a, self.s = self.net(x, self.s)
        a = a[0].numpy(); return np.concatenate([a[:, 0], a[:, 1]])


def rollout(p, n, net, teacher, beta_on):
    """one episode; the student acts unless beta_on (then the teacher does); the teacher labels every tick in the shadow"""
    W = R.World(p, n); T = W.T; nt = int(R.T_END / DTT); nd = int(R.T_DROP / DTT); st = Student(net, n) if net is not None else None
    tch = R.Switch(W, 1, 'true', 'wrap') if teacher else None; X, Y = [], []; z = np.zeros(nt); nseg = np.zeros(nt)
    for t in range(nt):
        if t == nd: W.drop_post()
        own, P = W.senses(); x = feats(W, own, P, t)
        at = tch(W, own, P, t) if tch else None; a = at if beta_on or st is None else st(W, own, P, t)
        if teacher: X.append(x); Y.append(np.stack([at[:n], at[n:]], 1).astype(np.float32))
        T.step(a, np.zeros(n), TICK); W.hold(); nseg[t] = len(W.contacts()); z[t] = T.d.xpos[W.ob][2]
    drop = W.z0 - z[-1]; touch_end = nseg[-10:].max() > 0
    res = dict(held=bool(drop < 0.10 and touch_end), caught=bool(drop < 0.5 and nseg[-1] > 0), touched=bool(nseg[:nd].max() > 0), launched=bool(z.max() > tt.BASEZ + 0.1),
               drop=float(drop), nseg=nseg)
    return (np.array(X), np.array(Y), res) if teacher else res


def _roll(a):
    torch.set_num_threads(1); p, n, sd, teacher, beta_on = a; net = None
    if sd is not None: net = Vol(); net.load_state_dict(sd); net.eval()
    return rollout(p, n, net, teacher, beta_on)


def pool_map(fn, jobs):
    from multiprocessing import get_context
    with get_context('fork').Pool(int(E('PROCS', '4'))) as pool: return pool.map(fn, jobs)


def train(net, data, steps, lr=3e-3, log=None):
    """data: list of (X (T, n, NX), Y (T, n, 2)); batches of same-n episodes, truncated BPTT over CH ticks"""
    torch.set_num_threads(int(E('TTHREADS', '4'))); opt = torch.optim.Adam(net.parameters(), lr=lr); sch = torch.optim.lr_scheduler.CosineAnnealingLR(opt, steps); rng = np.random.default_rng(0); CH = 50
    byn = {}
    for X, Y in data: byn.setdefault(X.shape[1], []).append((X, Y))
    for it in range(steps):
        n = rng.choice(sorted(byn)); idx = rng.choice(len(byn[n]), min(16, len(byn[n])), replace=False)
        X = torch.from_numpy(np.stack([byn[n][i][0] for i in idx])); Y = torch.from_numpy(np.stack([byn[n][i][1] for i in idx])); B, Tn = X.shape[:2]
        s = net.init(B, n); tot = 0.0
        for c0 in range(0, Tn, CH):
            loss = 0.0
            for t in range(c0, min(Tn, c0 + CH)): a, s = net(X[:, t], s); loss = loss + (((a[..., 0] - a[..., 1]) - (Y[:, t, :, 0] - Y[:, t, :, 1])) ** 2).mean()   # error in aR - aL
            opt.zero_grad(); (loss / CH).backward(); nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step(); tot += float(loss)
            s = {k: v.detach() for k, v in s.items()}
        sch.step()
        if log is not None and it % 20 == 0: log(f'  step {it} n {n} mse {tot / Tn:.5f}')
    return net


def bc(seed):
    """behaviour cloning with DAgger: round 0 the teacher acts, then the student acts (teacher only labels), 3 rounds"""
    torch.manual_seed(seed); np.random.seed(seed); net = Vol(); sizes = [int(v) for v in E('SIZES', '12,16').split(',')]; per = int(E('PER', '60'))
    rounds = int(E('ROUNDS', '4')); steps = int(E('BCSTEPS', '500')); data = []; hist = []; t0 = time.time()
    log = lambda s: print(s, flush=True)
    for r in range(rounds):
        ps = R.sample_objects(per, 40_000 + 1000 * seed + 100 * r); sd = None if r == 0 else {k: v.clone() for k, v in net.state_dict().items()}
        jobs = [(p, n, sd, True, r == 0) for n in sizes for p in ps]; out = pool_map(_roll, jobs)
        data += [(X, Y) for X, Y, _ in out]; held = float(np.mean([q['held'] for _, _, q in out]))
        log(f'round {r}: {"teacher" if r == 0 else "student"} held {held:.2f} on {len(jobs)} episodes; data {len(data)} episodes; {time.time() - t0:.0f}s')
        hist.append(dict(round=r, actor='teacher' if r == 0 else 'student', held=held)); train(net, data, steps, log=log)
    torch.save(net.state_dict(), f'{HERE}/runs/tglue_bc_{seed}.pt')
    json.dump(dict(seed=seed, sizes=sizes, per=per, rounds=rounds, steps=steps, hist=hist), open(f'{OUT}/glue_bc_{seed}.json', 'w'), indent=1)


def evaluate(sd, sizes=(12, 16, 24), count=None):
    count = count or int(E('COUNT', '100')); ps = R.sample_objects(count, 31_000); res = {}
    out = pool_map(_roll, [(p, n, sd, False, False) for n in sizes for p in ps])
    for i, n in enumerate(sizes):
        r = out[i * count:(i + 1) * count]; res[n] = {k: float(np.mean([q[k] for q in r])) for k in ('held', 'caught', 'touched', 'launched')}
    return res


def ev(seed):
    f = E('NET', f'{HERE}/runs/tglue_bc_{seed}.pt'); sd = torch.load(f); res = evaluate(sd)
    for n, r in res.items(): print(seed, n, json.dumps(r), flush=True)
    json.dump(dict(net=os.path.basename(f), res=res), open(f'{OUT}/glue_eval_{seed}{E("TAG", "")}.json', 'w'), indent=1)


def score(res):
    """per episode: held 1, caught 0.5, plus a little for touching in the last second; flinging is never rewarded"""
    return float(res['held']) + 0.5 * float(res['caught']) + 0.2 * float(res['nseg'][-50:].clip(0, 3).mean() / 3) - 1.0 * float(res['launched'])


def _es(a):
    torch.set_num_threads(1); p, n, sd = a; net = Vol(); net.load_state_dict(sd); net.eval(); return score(rollout(p, n, net, False, False))


def es(seed):
    """ES (antithetic, rank-normalised, Adam) on the glue only: hubs, transmitters, long links, dial; the teacher is gone"""
    net = Vol(); net.load_state_dict(torch.load(f'{HERE}/runs/tglue_bc_{seed}.pt')); gp = net.glue_params()
    vec = lambda: torch.cat([q.detach().flatten() for q in gp]).numpy().copy()
    def setv(v):
        i = 0
        for q in gp: k = q.numel(); q.data.copy_(torch.from_numpy(v[i:i + k].reshape(q.shape)).float()); i += k
    th = vec(); nparam = len(th); gens, pop, sig, lr = int(E('GENS', '15')), int(E('POP', '8')), float(E('SIG', '0.03')), float(E('ESLR', '0.01'))
    sizes = [int(v) for v in E('SIZES', '12,16').split(',')]; K = int(E('K', '8')); rng = np.random.default_rng(seed); m = np.zeros(nparam); v2 = np.zeros(nparam); hist = []
    print(json.dumps(dict(seed=seed, nparam=nparam, gens=gens, pop=pop, sig=sig, K=K, sizes=sizes)), flush=True); best = (-9, th.copy())
    for g in range(gens):
        ps = R.sample_objects(K, 60_000 + 100 * seed + g); eps = rng.standard_normal((pop, nparam)); cands = [th + sig * e for e in eps] + [th - sig * e for e in eps] + [th]
        sds = []
        for c in cands: setv(c); sds.append({k: v.clone() for k, v in net.state_dict().items()})
        sc = np.array(pool_map(_es, [(p, n, sd) for sd in sds for n in sizes for p in ps])).reshape(len(cands), -1).mean(1)
        rk = np.argsort(np.argsort(sc[:-1])) / (2 * pop - 1) - 0.5; gr = (rk[:pop] - rk[pop:]) @ eps / (pop * sig)
        m = 0.9 * m + 0.1 * gr; v2 = 0.999 * v2 + 0.001 * gr ** 2; th = th + lr * (m / (1 - 0.9 ** (g + 1))) / (np.sqrt(v2 / (1 - 0.999 ** (g + 1))) + 1e-8)
        if sc[-1] > best[0]: best = (float(sc[-1]), cands[-1].copy())
        hist.append(dict(gen=g, centre=float(sc[-1]), mean=float(sc[:-1].mean()), max=float(sc[:-1].max()))); print(json.dumps(hist[-1]), flush=True)
    # the saved net is the final centre; 'best' (highest centre score) is kept too, but each generation draws new objects, so it is partly picked by easy objects
    setv(th); torch.save(net.state_dict(), f'{HERE}/runs/tglue_es_{seed}.pt'); setv(best[1]); torch.save(net.state_dict(), f'{HERE}/runs/tglue_es_{seed}_best.pt')
    json.dump(dict(hist=hist, best=best[0]), open(f'{OUT}/glue_es_{seed}.json', 'w'), indent=1)


if __name__ == '__main__' and len(sys.argv) > 1:
    if sys.argv[1] != 'anim': {'bc': bc, 'eval': ev, 'es': es}[sys.argv[1]](int(sys.argv[2]))


def trace(p, n, ctl_maker):
    W = R.World(p, n); T = W.T; nt = int(R.T_END / DTT); nd = int(R.T_DROP / DTT); ctl = ctl_maker(W); tr = []; nseg = np.zeros(nt); z = np.zeros(nt)
    for t in range(nt):
        if t == nd: W.drop_post()
        own, P = W.senses(); a = ctl(W, own, P, t); T.step(a, np.zeros(n), TICK); W.hold(); nseg[t] = len(W.contacts()); z[t] = T.d.xpos[W.ob][2]
        tr.append((T.points().copy(), T.d.xpos[W.ob][[0, 2]].copy(), T.d.xmat[W.ob].reshape(3, 3)[[0, 2]][:, [0, 2]].copy()))
    return tr, bool(W.z0 - z[-1] < 0.10 and nseg[-10:].max() > 0)


def anim(seed=None):
    """columns: scaffold (16 segments), trained volume after ES on 16 and on 24 segments; rows: test objects"""
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.animation import FuncAnimation, PillowWriter
    seed = seed or 2; sd = torch.load(E('NET', f'{HERE}/runs/tglue_es_{seed}.pt')); net = Vol(); net.load_state_dict(sd); net.eval()
    ps = R.sample_objects(100, 31_000); items = [int(v) for v in E('ITEMS', '0,1,2,3').split(',')]
    cols = [('scaffold (hand-written), 16 seg', 16, lambda W: R.Switch(W, 1, 'true', 'wrap')), ('trained volume, 16 seg', 16, lambda W: Student(net, 16)), ('trained volume, 24 seg (never trained)', 24, lambda W: Student(net, 24))]
    rows = [[(lab, n, *trace(ps[i], n, mk), ps[i]) for lab, n, mk in cols] for i in items]; nt = len(rows[0][0][2]); nd = int(R.T_DROP / DTT)
    fig, axs = plt.subplots(len(rows), len(cols), figsize=(2.6 * len(cols), 2.6 * len(rows))); axs = np.atleast_2d(axs)
    def draw(f):
        for r_, row in enumerate(rows):
            for c_, (lab, n, tr, held, p) in enumerate(row):
                ax = axs[r_, c_]; ax.clear(); P, o, Rm = tr[f]; ax.fill_between([-1.4, 1.4], tt.BASEZ + 0.02, tt.BASEZ + 0.1, color='0.3')
                if f < nd: ax.plot([p['x'] + p['bx']] * 2, [0.0, p['z'] - p['bz']], color='0.6', lw=3)
                Q = F.obj_outline(p, o, Rm); ax.fill(Q[:, 0], Q[:, 1], color=(0.3, 0.7, 0.3))
                for j in range(n): ax.plot(P[j:j + 2, 0], P[j:j + 2, 1], '-', color=(0.75, 0.35, 0.55), lw=1.0 + 6 * tt.radii(n)[j] / tt.R0, solid_capstyle='round')
                ax.set_xlim(-1.4, 1.4); ax.set_ylim(0.3, tt.BASEZ + 0.1); ax.set_aspect('equal'); ax.set_xticks([]); ax.set_yticks([])
                ax.set_title(f'{lab}\n{f * DTT:.1f} s ' + ('on post' if f < nd else 'let go') + (f'  {"HELD" if held else "dropped"}' if f >= nt - 11 else ''), fontsize=7)
    path = f'{OUT}/glue_anim_{seed}.gif'; a = FuncAnimation(fig, draw, frames=list(range(0, nt, 3)) + [nt - 1] * 15); a.save(path, writer=PillowWriter(fps=20)); plt.close(fig); print(path)


if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'anim': anim(int(sys.argv[2]) if len(sys.argv) > 2 else None)
