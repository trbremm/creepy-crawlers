"""CHOOSER school: pick ONE of several near-equal options on a ring, HOLD it while the options flicker, LET GO when they vanish.
(neurons/PLAN.md; thread "Add neuron types, starting with inhibition", 2026-12-09.) The skill no school has made so far: spider gap pick 0/8
(spider/gap_school.py, choose_school.py, LOG 2026-12-09 08:50), antenna commit 11 designs (library/commit.py, LOG 00:51).

Ring: N columns of one shared part (neurons/typed.TypedRing; averaged links; density 0.5-3x per batch, jitter 0.05; first CURR steps at 1x).
Each column hears its field value f_i. Read-out per column; the answer is the ring arrow (2/N) sum o_i (cos, sin).
Episode: NSC scenes, each TON ticks of options then TOFF ticks of nothing (the release).
  Options: 1-5 smooth peaks (0.6-2 columns wide) on the ring; in TIEP of scenes the top 2-3 are within 5% of each other. Every FLICK ticks
  every peak's height is redrawn within +-FL of its base, so near-tied peaks swap places over and over (a tick-by-tick argmax switches).
  Right answers: peaks with base height >= TIE x the highest base.
Target: from tick SET to TON, a bump (0.6 column wide) at ONE right peak, the same one for the whole window, height = its base height;
any right peak is accepted (loss = the smallest over them), so the ring must break ties itself and then keep its choice.
After release (ticks TON + 3 .. end): zero.
Arms by env: KI=0 untyped (the baseline, = vision/stack ring); KI=4 IMODE=local|pool|both TAUI=1|0.3 (typed inhibitory points).
  SEED=1 KI=4 IMODE=pool python neurons/chooser_school.py -> neurons/runs/<name>.pt, neurons/results/<name>.json
  python neurons/chooser_school.py base   -> baselines (copy, field^4, tick argmax, argmax with hysteresis) on the test scenes"""
import os, sys, json, time, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import typed as TY
torch.set_num_threads(int(os.environ.get('THREADS', '1')))
E = lambda k, d: type(d)(os.environ.get(k, d))
SEED, STEPS, KI, IMODE, TAUI = E('SEED', 1), E('STEPS', 3000), E('KI', 4), E('IMODE', 'pool'), E('TAUI', 1.0)
CURR, LR, BATCH, TAG, INIT = E('CURR', 500), E('LR', 0.01), E('BATCH', 32), E('TAG', ''), E('INIT', '')
NS = [int(v) for v in os.environ.get('NS', '12,16,20').split(',')]
MS = [float(v) for v in os.environ.get('MS', '0.5,0.75,1,2,3').split(',')]
NSC, TON, TOFF, SET, FLICK, FL, TIE, TIEP, SIG = 3, 30, 10, 8, 4, 0.08, 0.9, 0.6, 0.6
SET_TRAIN = E('SET_TRAIN', SET)
WIDE = E('WIDE', 0)    # round 8: options up to 5 columns wide, a third flat-topped, and a whole-scene scale 0.15-1 (faint scenes)        # first scored tick in TRAINING (the test window stays from SET = 8)
FL0, FLCURR = FL, E('FLCURR', 0)
os.makedirs(f'{HERE}/runs', exist_ok=True); os.makedirs(f'{HERE}/results', exist_ok=True)


def name_of():
    if INIT.startswith('from:'): return INIT[5:] + '_cont' + TAG
    return (f'chooser_u' if KI == 0 else f'chooser_i{KI}{IMODE}' + ('' if TAUI == 1 else f'_tau{TAUI:g}') + ('' if TY.POOLNORM == 'mean' else '_' + TY.POOLNORM)) + ('_' + INIT if INIT else '') + TAG + f'_s{SEED}'


def init_wta(net):
    """INIT=wta: start from a hand winner-take-all regime (scaffolding, then trained): strong self term (bistable columns), negative
    excitatory bias, input gain 4, a weak positive local kernel, inhibitory points hear only the local rates, pool gain 3 on E points, read-out
    0.12 per E point. Places stay the seed's."""
    ki = net.tags['ki']; Em = torch.arange(TY.K) < TY.K - ki
    with torch.no_grad():
        b = net.base; b.A.fill_(3.0); b.B.copy_(torch.tensor([0.5, 0.25, 0.0, 0.0])); b.G.zero_()
        b.gin.copy_(torch.where(Em, torch.tensor(4.0), torch.tensor(0.0))[:, None] + 0.05 * torch.randn(TY.K, 1))
        b.bias.copy_(torch.where(Em, torch.tensor(-2.0), torch.tensor(0.0))); b.ro.copy_(Em.float()[:, None] * 0.12); b.c.zero_()
        net.gp_raw.copy_(torch.where(Em, torch.tensor(float(np.log(np.expm1(3.0)))), torch.tensor(-5.0)))


def episodes(B, N, rng):
    """-> F [B, T, N] field per tick, Y [B][scene] = [(angle, base height)] right answers"""
    T = NSC * (TON + TOFF); ph = 2 * np.pi * np.arange(N) / N; F = np.zeros((B, T, N), np.float32); Y = []
    for b in range(B):
        ys = []
        for j in range(NSC):
            k = int(rng.integers(1, 6)); c = rng.uniform(0, 2 * np.pi, k); w = rng.uniform(0.6, 5.0 if WIDE else 2.0, k) * 2 * np.pi / N; h = rng.uniform(0.25, 1.0, k)
            if k > 1 and rng.random() < TIEP:
                n = min(k, int(rng.integers(2, 4))); top = rng.uniform(0.5, 1.0); h[:n] = top * (1 - 0.05 * rng.random(n))
            if WIDE: h = h * rng.uniform(0.15, 1.0)
            dd = np.remainder(ph[None] - c[:, None] + np.pi, 2 * np.pi) - np.pi; shape = np.exp(-dd ** 2 / (2 * w[:, None] ** 2))
            if WIDE: flat = rng.random(k) < 0.33; shape = np.where(flat[:, None], np.minimum(1.0, 1.6 * shape), shape)
            near = np.argmin(np.abs(dd), 1); P0 = h[:, None] * shape; f0 = P0.max(0)
            win = [(float(c[i]), float(h[i])) for i in range(k) if P0[i, near[i]] >= f0[near[i]] - 1e-6 and h[i] >= TIE * h.max()]
            if not win: win = [(float(ph[int(np.argmax(f0))]), float(f0.max()))]
            ys.append(win); t0 = j * (TON + TOFF)
            for t in range(0, TON, FLICK):
                hh = h * (1 + FL * rng.uniform(-1, 1, k)); F[b, t0 + t:t0 + min(t + FLICK, TON)] = (hh[:, None] * shape).max(0)
        Y.append(ys)
    return torch.tensor(F), Y


def patterns(cands, N):
    ph = 2 * math.pi * torch.arange(N) / N; c = torch.tensor([a for a, _ in cands]); h = torch.tensor([v for _, v in cands])
    d = torch.remainder(ph[None] - c[:, None] + math.pi, 2 * math.pi) - math.pi; return h[:, None] * torch.exp(-(d / (2 * math.pi / N)) ** 2 / (2 * SIG ** 2))


def run(p, F, N, m, rng, noise=0.0):
    R = TY.TypedRing(p, N, m, rng, F.shape[0]); return torch.stack([R.step(F[:, t, :, None], noise) for t in range(F.shape[1])], 1)


def loss_fn(o, Y, N):
    tot = 0.0; B = o.shape[0]
    for j in range(NSC):
        t0 = j * (TON + TOFF); on = o[:, t0 + SET_TRAIN:t0 + TON]; off = o[:, t0 + TON + 3:t0 + TON + TOFF]
        tot = tot + (off ** 2).mean() * B
        for b in range(B):
            pat = patterns(Y[b][j], N); tot = tot + ((on[b][None] - pat[:, None]) ** 2).mean((1, 2)).min()
    return tot / (NSC * B)


def arrow(o):
    N = o.shape[-1]; ph = 2 * math.pi * torch.arange(N) / N
    return torch.stack([(o * torch.cos(ph)).sum(-1), (o * torch.sin(ph)).sum(-1)], -1) * (2.0 / N)


def judge(o, Y, N):
    """o [B, T, N] read-outs -> per scene: one (arrow at a right peak, last 10 on-ticks), kept (every tick SET..TON within half a column of
    the SAME right peak), released (arrow length after release < 0.25 of a unit bump's), tie flag"""
    col = 2 * math.pi / N; ul = float(torch.hypot(*arrow(patterns([(0.0, 1.0)], N))[0])); rows = []
    for j in range(NSC):
        t0 = j * (TON + TOFF); mv = arrow(o[:, t0 + TON - 10:t0 + TON].mean(1)); at = arrow(o[:, t0 + SET:t0 + TON]); off = arrow(o[:, t0 + TON + 5:t0 + TON + TOFF])
        for b in range(o.shape[0]):
            c = np.array([a for a, _ in Y[b][j]]); g = math.atan2(float(mv[b, 1]), float(mv[b, 0]))
            dc = np.abs(np.remainder(c - g + np.pi, 2 * np.pi) - np.pi); i = int(np.argmin(dc))
            gt = torch.atan2(at[b, :, 1], at[b, :, 0]).numpy(); dt = np.abs(np.remainder(c[i] - gt + np.pi, 2 * np.pi) - np.pi)
            rows.append((dc[i] < 0.5 * col, bool((dt < 0.5 * col).all()), float(torch.hypot(off[b, :, 0], off[b, :, 1]).mean()) < 0.25 * ul, len(c) > 1))
    r = np.array(rows, dtype=bool); tie = r[:, 3]; all_ = np.ones(len(r), bool)
    f = lambda col_, sel: float(r[sel, col_].mean()) if sel.any() else None
    return dict(one=f(0, all_), kept=f(1, all_), released=f(2, all_), one_ties=f(0, tie), kept_ties=f(1, tie), n=len(rows), n_ties=int(tie.sum()))


@torch.no_grad()
def score(p, N, m, seed, B=96):
    F, Y = episodes(B, N, np.random.default_rng(seed)); return judge(run(p, F, N, m, np.random.default_rng(seed + 1)), Y, N)


def baselines(N=16, seed=777 + 16):
    """hand references on the test scenes: copy the field, field^4, a tick-by-tick argmax bump, argmax with hysteresis (switch only when
    another column beats the held one by 20%; clear when the field is empty): the hand rule a trained chooser should match"""
    F, Y = episodes(96, N, np.random.default_rng(seed)); B, T, _ = F.shape; out = {}
    unit = lambda idx, hgt: hgt[:, None] * patterns([(2 * math.pi * i / N, 1.0) for i in range(N)], N)[idx]
    out['copy'] = judge(F, Y, N); out['pow4'] = judge(F ** 4, Y, N)
    am = F.argmax(-1); hm = F.max(-1).values; out['argmax_tick'] = judge(torch.stack([unit(am[:, t], hm[:, t]) for t in range(T)], 1), Y, N)
    held = torch.full((B,), -1); o = []
    for t in range(T):
        f = F[:, t]; best = f.argmax(-1); mx = f.max(-1).values
        cur = torch.where(held >= 0, f.gather(1, held.clamp(min=0)[:, None])[:, 0], torch.zeros(B))
        sw = (held < 0) | (mx > 1.2 * cur); held = torch.where(mx < 0.05, torch.full_like(held, -1), torch.where(sw, best, held))
        o.append(torch.where((held >= 0)[:, None], unit(held.clamp(min=0), f.gather(1, held.clamp(min=0)[:, None])[:, 0]), torch.zeros(B, N)))
    out['argmax_hyst'] = judge(torch.stack(o, 1), Y, N)
    return out


def main():
    if sys.argv[1:] == ['base']:
        b = baselines(); print(json.dumps(b, indent=1)); json.dump(b, open(f'{HERE}/results/chooser_baselines.json', 'w'), indent=1); return
    torch.manual_seed(SEED); rng = np.random.default_rng(SEED + 31); name = name_of()
    net = TY.TypedPart(SEED, 1, KI, IMODE, TAUI)
    if INIT == 'wta': init_wta(net)
    if INIT.startswith('from:'):                         # continue a run (LOG: continue good seeds rather than restart)
        q = torch.load(f'{HERE}/runs/{INIT[5:]}.pt')
        with torch.no_grad():
            b = net.base; b.r_raw.copy_(torch.logit(q['r'])); b.th.copy_(q['th']); b.z_raw.copy_(torch.logit(q['z']))
            for k in ('B', 'G', 'A', 'bias', 'gin', 'ro', 'c'): getattr(b, k).copy_(q[k])
            net.Bi_raw.copy_(q['Bi_raw']); net.gp_raw.copy_(q['gp_raw'])
    opt = torch.optim.Adam(net.parameters(), lr=LR); t0 = time.time(); hist = []
    for step in range(1, STEPS + 1):
        N = int(rng.choice(NS)); m = 1.0 if step <= CURR else float(rng.choice(MS))
        global FL, WIDE
        if FLCURR: FL = FL0 * min(1.0, step / FLCURR)    # FLCURR: flicker grows from 0 over the first FLCURR steps (pick first, then hold)
        F, Y = episodes(BATCH, N, rng)
        o = run(net.params(), F, N, m, rng, TY.W2.NOISE); loss = loss_fn(o, Y, N)
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if step % 100 == 0 or step == 1:
            hist.append(dict(step=step, N=N, m=m, loss=round(loss.item(), 5))); print(f'{name} step {step} N {N} m {m} loss {loss.item():.4f} {time.time() - t0:.0f}s', flush=True)
        if step % 500 == 0: torch.save(net.params(True), f'{HERE}/runs/{name}.pt')
    p = net.params(True); torch.save(p, f'{HERE}/runs/{name}.pt'); sc = {}
    global WIDE
    w0 = WIDE; WIDE = 1
    for m in (1.0, 2.0): sc[f'wide_N16_m{m:g}'] = score(p, 16, m, 991); print(f'{name} wide test N 16 m {m}: {sc[f"wide_N16_m{m:g}"]}', flush=True)
    WIDE = w0
    for N in (12, 16, 24, 32):
        for m in (0.5, 1.0, 2.0, 3.0):
            if N != 16 and m != 1.0: continue
            sc[f'N{N}_m{m:g}'] = score(p, N, m, 777 + N); print(f'{name} test N {N} m {m}: {sc[f"N{N}_m{m:g}"]}', flush=True)
    json.dump(dict(name=name, env=dict(SEED=SEED, STEPS=STEPS, KI=KI, IMODE=IMODE, TAUI=TAUI, POOLNORM=TY.POOLNORM, INIT=INIT, FLCURR=FLCURR, SET_TRAIN=SET_TRAIN, WIDE=WIDE, CURR=CURR, NS=NS, MS=MS), hist=hist, scores=sc,
                   minutes=round((time.time() - t0) / 60, 1)), open(f'{HERE}/results/{name}.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
