"""Shelf-wide settle ladder (owner 2026-12-13 11:02, "Both, measured before results"; log 2026-12-13 1126 and after).
Which parts lose below 1x, and how few free numbers bring each back? Two predictors are measured FIRST, on the part at 1x (no jitter):
  L    linearity: mean of 1 - tanh^2(u) over part points and ticks (1 = all in the straight part of tanh, 0 = all saturated)
  BW   fineness: share of each part slice's state variance NOT explained by ring harmonics 0-3 (least squares on the points' angles):
       what an 8-point ring cannot carry
Then each part's own test (library/avg_eval.py) at ½x on CLOUDS clouds (jitter 0.05), every strip built in the test settled by one rung:
  none | rowsum (0 free numbers: each point's row sum set to the 1x cloud's at the nearest angle) | global (1) | point (one gain per point) |
  link (one factor per link). Settling is offline and task-free: the ½x strip and the same slots at 1x (no jitter) get the same random slow
  field inputs (seed disjoint from every test), and the ½x strip's gains are fitted so its slice arrows match the 1x strip's.
  python library/settle_survey.py predict <parts>   -> results/settle_survey/predict.json
  python library/settle_survey.py ladder <part>     -> results/settle_survey/<part>.json"""
import os, sys, json, math, time
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import port as PT, fieldpart as FP, legwhy as L, avg_eval as AE, lib
torch.set_num_threads(1)
CLOUDS = int(os.environ.get('CLOUDS', '3')); STEPS = int(os.environ.get('SETTLE_STEPS', '60')); M = float(os.environ.get('M', '0.5'))
OUT = f'{HERE}/results/settle_survey'; os.makedirs(OUT, exist_ok=True)
MAIN = dict(relay=('followed_j4_24', +1), body=('followed_ports_every6_24', +1), invert=('followed_ports_every6_24', +1), seek=('rmse_late1', -1),
            antenna=('rmse_late1', -1), mult=('rmse_late1', -1), nangle=('cos_rmse', -1), angle=('gain_rmse', -1), leg=('walk_ratio', +1))


def slow_fields(B, T, nf, rng):
    t = torch.arange(T).float()[None, :, None, None]; P = torch.tensor(rng.uniform(10, 40, (B, 1, nf, 2)), dtype=torch.float32)
    ph = torch.tensor(rng.uniform(0, 2 * math.pi, (B, 1, nf, 2)), dtype=torch.float32); a = torch.tensor(rng.uniform(0.2, 1.0, (B, 1, nf, 2)), dtype=torch.float32)
    return a * torch.sin(2 * math.pi * t / P + ph)


@torch.enable_grad()
def fit(st, ref, mode, rng):
    if mode == 'rowsum': st.W = st.W * L.rowsum_gain(st, ref)[:, None]; return
    # controls (log 1203 owed): 'shuf' = per-link factors fitted to the 1x strip's answers to OTHER inputs (shuffled targets);
    # 'readout' = one gain per point on the read-out only (same freedom as 'point', links untouched)
    nf = len(st.fidx); W0 = st.W.clone(); rd0 = st.rd.clone(); B, T = 8, 40; base = 'link' if mode == 'shuf' else mode
    e = torch.zeros(1 if base == 'global' else st.N, 1 if base in ('point', 'global', 'readout') else st.N, requires_grad=True); opt = torch.optim.Adam([e], lr=0.05)
    for it in range(STEPS):
        f = slow_fields(B, T, nf, rng) if nf else None
        g = slow_fields(B, T, nf, rng) if (nf and mode == 'shuf') else f
        with torch.no_grad():
            h = ref.zeros(B); ys = []
            for t in range(T): h, ar = ref.step(h, g[:, t] if nf else None); ys.append(ar)
        if mode == 'readout': st.rd = rd0 * (1 + torch.tanh(e))
        else: st.W = W0 * (1 + torch.tanh(e))
        h = st.zeros(B); xs = []
        for t in range(T): h, ar = st.step(h, f[:, t] if nf else None); xs.append(ar)
        loss = ((torch.stack(xs, 1) - torch.stack(ys, 1))[:, 5:] ** 2).mean(); opt.zero_grad(); loss.backward(); opt.step()
    if mode == 'readout': st.rd = (rd0 * (1 + torch.tanh(e))).detach()
    else: st.W = (W0 * (1 + torch.tanh(e))).detach()


def route(mode, m, seed):
    rng = np.random.default_rng(seed); frng = np.random.default_rng(seed + 555555)
    def mk(slots, loop=False):
        st = FP.CloudStrip(slots, m, rng, loop=loop) if mode != 'exact1' else FP.CloudStrip(slots, 1.0, rng, sigma=0.0, loop=loop)
        if mode not in ('none', 'exact1'): fit(st, FP.CloudStrip(slots, 1.0, rng, sigma=0.0, loop=loop), mode, frng)
        return st
    PT.Strip = mk


def load(name):
    meta = lib.meta(name); return meta, (FP.load(name) if meta.get('field') else lib.load(name))


def predict(names):
    res = {}
    for name in names:
        rec = dict(u=[], h=[])
        orig = FP.CloudStrip.step
        def step(self, h, fields=None, noise=0.0, _o=orig):
            u = self.A * h + h @ self.W.T + self.base; pi = ~self.isf
            rec['u'].append(u[:, pi].detach().flatten()); rec['h'].append((h.detach(), self))
            return _o(self, h, fields, noise)
        FP.CloudStrip.step = step; route('exact1', 1.0, 4242)
        try: AE.test(name)
        finally: FP.CloudStrip.step = orig; PT.Strip = AE._Plain
        u = torch.cat(rec['u'][::7][:400]); Lin = float((1 - torch.tanh(u) ** 2).mean()); sat = float((u.abs() > 1.5).float().mean())
        un = []; picks = rec['h'][::11][:200]
        for h, st in picks:
            for s in sorted(set(st.sl[~st.isf].tolist())):
                idx = ((st.sl == s) & ~st.isf).nonzero().flatten(); th = st.th[idx]
                if len(idx) < 9: continue
                X = torch.stack([torch.ones_like(th)] + [f(k * th) for k in (1, 2, 3) for f in (torch.cos, torch.sin)], 1)
                Y = h[:, idx].T; Yc = Y - Y.mean(1, keepdim=True)   # points x batch; variance over points (the ring pattern)
                Xn, Yn = X.double().numpy(), Y.double().numpy(); sol = np.linalg.lstsq(Xn, Yn, rcond=1e-6)[0]; r = Yn - Xn @ sol
                tot = float((Yc.double() ** 2).sum())
                if tot > 1e-6 * Yc.numel(): un.append(min(1.0, float((r ** 2).sum()) / tot))
        res[name] = dict(L=round(Lin, 3), sat=round(sat, 3), BW=round(float(np.mean(un)), 4))
        print(name, res[name], flush=True)
    json.dump(res, open(f'{OUT}/predict.json', 'w'), indent=1)


def ladder(name):
    meta, _ = load(name); key, sgn = MAIN[meta['job']]; res = dict(part=name, key=key, sign=sgn, m=M, clouds=CLOUDS, steps=STEPS); t0 = time.time()
    prev = f'{OUT}/{name}.json'
    if os.environ.get('TAG') and os.path.exists(prev): res['exact1'] = json.load(open(prev))['exact1']
    else: route('exact1', 1.0, 4242); res['exact1'] = AE.test(name); PT.Strip = AE._Plain
    print(name, 'exact 1x', res['exact1'], flush=True)
    for mode in os.environ.get('RUNGS', 'none,rowsum,global,point,link').split(','):
        sc = []
        for c in range(CLOUDS):
            route(mode, M, 3000 + c)
            try: sc.append(AE.test(name))
            finally: PT.Strip = AE._Plain
        res[mode] = sc; v = [s[key] for s in sc]
        print(name, f'{mode:6s} {key} mean {np.mean(v):.3f} ({", ".join(f"{x:.3f}" for x in v)})  {time.time() - t0:.0f}s', flush=True)
        json.dump(res, open(f'{OUT}/{name}{os.environ.get("TAG", "")}.json', 'w'), indent=1)


if __name__ == '__main__':
    {'predict': lambda a: predict(a), 'ladder': lambda a: [ladder(n) for n in a]}[sys.argv[1]](sys.argv[2:])
