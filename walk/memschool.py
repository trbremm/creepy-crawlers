"""Memory schools: isolated lessons where memory is the only way to score (owner: "a foundational memory lobe ... emergent
instead of by design. Think of isolated schools", LOG 2026-12-03).
  SCHOOL=hold CELL=gate SEED=1 python memschool.py
One generic lobe for every school: 7 input sockets, N (24) units, 2 output sockets. Nothing in it is a slot or a register.
  inputs : flash left, flash right, "answer now", found food, found nothing, I chose left, I chose right
  outputs: left / right (the larger one is the answer)
The lobe ticks every 0.1 s.
Schools (score = share of right answers; a lobe with no memory gets the ceiling in brackets):
  hold    a flash on one side (0.2 s), a silence, then "answer now": which side was it?                         [50%]
  latest  1 to 4 flashes on random sides at random times, a silence, then "answer now": which side was LAST?    [50%]
  bandit  "which side is good today": 8 choices in a row with silences between. Each day one side has food, at random.
          After a choice the lobe is told what it chose and whether it found food. Scored on choices 2 to 8.     [50%]
Cells (substrates), compared:
  dense   every unit sees every unit; each unit has its own learned leak (how fast it forgets)
  gate    the same with learned gates (a GRU): units can learn to hold or to let in
  ring    a volume: N units on a ring, each wired only to itself and 2 neighbours each side, ONE shared local rule (5 weights);
          inputs land at learned places on the ring, the answer is read from learned places
Training: gradient descent on the right answer (the lesson is given, the mechanism is not). The silence starts at up to 1 s and
grows by half each time the lobe is 95% right, up to 10 s. NOISE (0.1): random jitter on every unit while training (0 = none);
long addition (arith/) only generalised with a gate and with noise, so both are tested here.
Tests: silences 1, 2, 4 and 8 times the longest trained; bandit also with 16 choices. No noise in tests.
School `home` (way home, LOG 2026-12-03 11:20): the lobe is carried on a random wandering walk and is told only its own forward speed and
turn rate each tick (two more input sockets). Now and then it is asked (the "answer now" socket) and must give the direction home relative to
its own heading (sin, cos) and the distance (/ 30 m) on three more output sockets. Walks last up to 5 s at first and grow by half, up to 30 s,
each time the mean direction error is under 15 degrees. A lobe with no memory is 90 degrees off on average. Tests at 1, 2 and 4 times the longest walk.
Sockets from this entry on: 9 inputs, 5 outputs for every school (the 27 first runs have 7 and 2; their files say so).
LESION analysis: python memschool.py lesion  (silences groups of units in the trained lobes; results/mem_lesion.json).
Env: SCHOOL, CELL, SEED, N (24), STEPS (2000), NOISE (0.1), TAG. Outputs runs/mem_<school>_<cell>_<seed><tag>.pt (weights and unit traces of 64
test episodes, for looking inside), results/mem_<school>_<cell>_<seed><tag>.json."""
import os, sys, json, time
import numpy as np
import torch, torch.nn as nn, torch.nn.functional as Fn
HERE = os.path.dirname(os.path.abspath(__file__))
E = os.environ.get
NI, NO = 9, 5
MASK = None   # set to a 0/1 tensor over units to silence some of them (lesion tests)
TMAX = int(E('TMAX', '300'))
ACT = float(E('ACT', '0'))   # LOG 2026-12-04 14:40 (owner: energy demand, tied to nature's laws): loss += ACT * mean |unit activity|. Linear in activity, as the
# brain's signalling energy grows with firing rate (Attwell & Laughlin 2001); an L1 cost also favours sparse firing (Lennie 2003). (First version, never run: activity^2.)
ACT_NOW = [ACT]   # the cost actually applied this step (ACTRAMP ramps it in)
NOMEM = int(E('NOMEM', '0'))   # 1 = control lobe (REVIEW 05:25): every unit is reset before each tick, so it cannot hold anything; same training otherwise
DEV = 'cuda' if torch.cuda.is_available() and E('CPU', '') == '' else 'cpu'


class Lobe(nn.Module):
    def __init__(self, cell='gate', n=24, ni=NI, no=NO):
        super().__init__(); self.cell, self.n, self.ni = cell, n, ni; NI, NO = ni, no
        if cell == 'gate': self.core = nn.GRUCell(NI, n)
        elif cell == 'dense': self.win = nn.Linear(NI, n); self.rec = nn.Linear(n, n, bias=False); self.leak = nn.Parameter(torch.zeros(n))
        elif cell == 'ring': self.win = nn.Linear(NI, n); self.k = nn.Parameter(torch.randn(5) * 0.3); self.leak = nn.Parameter(torch.zeros(1))
        self.out = nn.Linear(n, NO)

    def step(self, x, h):
        if self.cell == 'gate': return self.core(x, h)
        if self.cell == 'dense': return h + torch.sigmoid(self.leak) * (torch.tanh(self.win(x) + self.rec(h)) - h)
        r = Fn.conv1d(Fn.pad(h[:, None, :], (2, 2), mode='circular'), self.k[None, None, :])[:, 0, :]
        return h + torch.sigmoid(self.leak) * (torch.tanh(self.win(x) + r) - h)


def episode(lobe, school, B, D, noise=0.0, trials=8, sample=True, keep=False):
    """Run B episodes with silences up to D ticks. Returns (loss, share right, [unit traces, sides] if keep)."""
    g = torch.Generator(device=DEV); g.manual_seed(int(torch.randint(0, 2 ** 31, (1,)).item())); R = lambda *s: torch.rand(*s, device=DEV, generator=g)
    h = torch.zeros(B, lobe.n, device=DEV); loss, right, cnt, tr = 0.0, 0.0, 0, []; AR = torch.arange(B, device=DEV); en = [0.0, 0]
    def tick(x):
        nonlocal h
        h = lobe.step(x, h * 0 if NOMEM else h); en[0] = en[0] + h.abs().mean(); en[1] += 1
        if MASK is not None: h = h * MASK
        if noise: h = h + noise * torch.randn_like(h)
        if keep: tr.append(h.detach().cpu())
        return lobe.out(h)[:, :2]
    NI = lobe.ni; Z = lambda: torch.zeros(B, NI, device=DEV)
    if school in ('hold', 'latest'):
        W = D if school == 'latest' else 2; T = 5 + W + D + 4; X = torch.zeros(B, T, NI, device=DEV); side = (R(B) < 0.5).long(); go = 5 + W + (R(B) * (D - 4)).long() + 4
        if school == 'hold': X[AR, 5, side] = 1; X[AR, 6, side] = 1
        else:
            ncue = 1 + (R(B) * 4).long(); last = torch.full((B,), -1, device=DEV)
            for j in range(4):
                t = 5 + (R(B) * W).long(); s = (R(B) < 0.5).long(); on = j < ncue; X[AR[on], t[on], s[on]] = 1
                X[AR[on], t[on], 1 - s[on]] = 0; newer = on & (t >= last); side = torch.where(newer, s, side); last = torch.where(newer, t, last)
        X[AR, go, 2] = 1
        for t in range(T):
            o = tick(X[:, t]); m = (go == t)
            if m.any(): loss = loss + Fn.cross_entropy(o[m], side[m], reduction='sum'); right += (o[m].argmax(1) == side[m]).float().sum().item(); cnt += int(m.sum())
        ENERGY_LAST[0] = float(en[0] / max(en[1], 1)); return loss / max(cnt, 1) + ACT_NOW[0] * en[0] / max(en[1], 1), right / max(cnt, 1), (torch.stack(tr, 1), side.cpu()) if keep else None
    good = (R(B) < 0.5).long(); per = []
    for k in range(trials):
        gap = 3 + int(R(1).item() * max(D - 3, 1))
        for _ in range(gap): tick(Z())
        x = Z(); x[:, 2] = 1; o = tick(x); ch = torch.multinomial(torch.softmax(o.detach(), 1), 1)[:, 0] if sample else o.argmax(1)
        if k > 0: loss = loss + Fn.cross_entropy(o, good, reduction='sum'); right += (o.argmax(1) == good).float().sum().item(); cnt += B
        per.append((o.argmax(1) == good).float().mean().item()); fb = Z(); fb[AR, 5 + ch] = 1; fb[AR, torch.where(ch == good, 3, 4)] = 1
        tick(fb); tick(fb)
    ENERGY_LAST[0] = float(en[0] / max(en[1], 1)); return loss / max(cnt, 1) + ACT_NOW[0] * en[0] / max(en[1], 1), right / max(cnt, 1), (torch.stack(tr, 1), good.cpu(), per) if keep else per


ENERGY_LAST = [0.0]


def lesion_by_position(lobe, school, D=100, k=6, B=400):
    """Share right with k neighbouring units silenced, starting at each unit (LOG 2026-12-04 14:10; same measure as results/mem_lesion_by_position.json)."""
    global MASK
    acc = []
    for st in range(lobe.n):
        m = torch.ones(lobe.n, device=DEV); m[[(st + j) % lobe.n for j in range(k)]] = 0; MASK = m[None, :]; acc.append(float(episode(lobe, school, B, D, 0.0, sample=False)[1]))
    MASK = None; return acc


def home_episode(lobe, B, T, noise=0.0):
    """Wandering walks of T ticks (0.1 s). Returns (loss, mean direction error in degrees, mean distance error in m)."""
    h = torch.zeros(B, lobe.n, device=DEV); pos = torch.zeros(B, 2, device=DEV); th = torch.rand(B, device=DEV) * 6.283; v = torch.rand(B, device=DEV) * 5; w = (torch.rand(B, device=DEV) - 0.5) * 3
    loss, ang, dis, cnt = 0.0, 0.0, 0.0, 0; ask_t = set(np.random.randint(max(T // 3, 1), T, 3).tolist()) | {T - 1}
    for t in range(T):
        ch = torch.rand(B, device=DEV) < 0.1; v = torch.where(ch, torch.rand(B, device=DEV) * 5, v); w = torch.where(ch, (torch.rand(B, device=DEV) - 0.5) * 3, w)
        th = th + w * 0.1; pos = pos + (v * 0.1)[:, None] * torch.stack([torch.cos(th), torch.sin(th)], 1)
        x = torch.zeros(B, lobe.ni, device=DEV); x[:, 7] = v / 5; x[:, 8] = w / 1.5; x[:, 2] = float(t in ask_t); h = lobe.step(x, h * 0 if NOMEM else h)
        if MASK is not None: h = h * MASK
        if noise: h = h + noise * torch.randn_like(h)
        if t in ask_t:
            o = lobe.out(h)[:, 2:5]; b = torch.atan2(-pos[:, 1], -pos[:, 0]) - th; d = pos.norm(dim=1); tgt = torch.stack([torch.sin(b), torch.cos(b), d / 30], 1)
            loss = loss + ((o - tgt) ** 2).mean(); e = torch.atan2(o[:, 0], o[:, 1]) - b; e = torch.atan2(torch.sin(e), torch.cos(e)).abs()
            far = d > 2.0; ang += float(torch.rad2deg(e[far]).mean()) if far.any() else 0.0; dis += float((o[:, 2] * 30 - d).abs().mean()); cnt += 1
    return loss / cnt, ang / cnt, dis / cnt


def main_home():
    cell, seed, n, steps, noise, tag = E('CELL', 'gate'), int(E('SEED', '1')), int(E('N', '24')), int(E('STEPS', '4000')), float(E('NOISE', '0.1')), E('TAG', '')
    name = f"mem_home_{cell}_{seed}{'_nomem' if NOMEM else ''}{tag}"
    if os.path.exists(f'{HERE}/results/{name}.json'): print('exists', name); return
    torch.manual_seed(seed); np.random.seed(seed); lobe = Lobe(cell, n).to(DEV); opt = torch.optim.Adam(lobe.parameters(), lr=3e-3); T, streak, hist, t0 = 50, 0, [], time.time()
    cfg = dict(school='home', cell=cell, seed=seed, n=n, tmax_s=TMAX / 10, ni=NI, no=NO, steps=steps, noise=noise, nomem=NOMEM, nparams=sum(p.numel() for p in lobe.parameters()), device=DEV); print(json.dumps(cfg), flush=True)
    for it in range(steps + 1):
        loss, ang, dis = home_episode(lobe, 128, T, noise)
        if it % 250 == 0: hist.append(dict(step=it, walk_s=T / 10, deg=ang, m=dis)); print(f'step {it:5d}  walks of {T / 10:4.1f} s  direction error {ang:5.1f} deg  distance error {dis:4.1f} m  {time.time() - t0:5.0f}s', flush=True)
        if it == steps: break
        opt.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_(lobe.parameters(), 1.0); opt.step(); streak = streak + 1 if ang < 15 else 0
        if streak >= 20 and T < TMAX: T = min(TMAX, int(T * 1.5)); streak = 0   # TMAX env (ticks of 0.1 s; default 300 = 30 s), LOG 2026-12-04 03:45
    out = dict(longest_trained_s=T / 10)
    with torch.no_grad():
        for mult in (1, 2, 4):
            r = np.mean([home_episode(lobe, 500, T * mult)[1:] for _ in range(4)], 0); out[f'deg_at_{mult}x'] = float(r[0]); out[f'm_at_{mult}x'] = float(r[1])
    torch.save(dict(state=lobe.state_dict(), cfg=cfg), f'{HERE}/runs/{name}.pt')
    json.dump(dict(config=cfg, history=hist, test=out, seconds=round(time.time() - t0)), open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    print(f"--- {name}: walks trained up to {out['longest_trained_s']:.0f} s; direction error at 1x / 2x / 4x: {out['deg_at_1x']:.0f} / {out['deg_at_2x']:.0f} / {out['deg_at_4x']:.0f} deg; distance error {out['m_at_1x']:.1f} / {out['m_at_2x']:.1f} / {out['m_at_4x']:.1f} m; {time.time() - t0:.0f}s", flush=True)


def lesion():
    """Silence groups of units in the trained hold / latest / bandit lobes: k units next to each other (on the ring: neighbours) against k units spread evenly."""
    global MASK
    out = {}
    for school in ('hold', 'latest', 'bandit'):
        for cell in ('ring', 'dense', 'gate'):
            for seed in (1, 2, 3):
                z = torch.load(f'{HERE}/runs/mem_{school}_{cell}_{seed}.pt', map_location=DEV, weights_only=False); lobe = Lobe(cell, 24, 7, 2).to(DEV); lobe.load_state_dict(z['state']); row = {}
                with torch.no_grad():
                    for k in (0, 6, 12, 18, 22):
                        for kind in ('together', 'spread'):
                            acc = []
                            for rep_ in range(4):
                                m = torch.ones(24, device=DEV); st = np.random.randint(24)
                                idx = [(st + j) % 24 for j in range(k)] if kind == 'together' else [int(st + j * 24 / max(k, 1)) % 24 for j in range(k)]
                                m[idx] = 0; MASK = m[None, :]; acc.append(episode(lobe, school, 500, 100, 0.0, sample=False)[1])
                            row[f'{k}_{kind}'] = float(np.mean(acc))
                MASK = None; out[f'{school}_{cell}_{seed}'] = row
                print(school, cell, seed, ' '.join(f"{a}:{b:.0%}" for a, b in row.items()), flush=True)
    json.dump(out, open(f'{HERE}/results/mem_lesion.json', 'w'), indent=1)


def main():
    if len(sys.argv) > 1 and sys.argv[1] == 'lesion': return lesion()
    if E('SCHOOL', 'hold') == 'home': return main_home()
    school, cell, seed, n, steps, noise, tag = E('SCHOOL', 'hold'), E('CELL', 'gate'), int(E('SEED', '1')), int(E('N', '24')), int(E("STEPS", "2000")), float(E('NOISE', '0.1')), E('TAG', '')
    name = f"mem_{school}_{cell}_{seed}{'_nomem' if NOMEM else ''}{tag}"
    if os.path.exists(f'{HERE}/results/{name}.json'): print('exists', name); return
    torch.manual_seed(seed); lobe = Lobe(cell, n).to(DEV); opt = torch.optim.Adam(lobe.parameters(), lr=3e-3); D, streak, hist, t0 = 10, 0, [], time.time()
    # LOG 2026-12-04 20:40: INIT (a tag, e.g. _ctl) starts from runs/mem_<school>_<cell>_<seed><INIT>.pt at the full 10 s silence; ACTRAMP (steps) ramps the
    # activity cost in; RBOUND=1 keeps the norm of the 2 side read-out rows at most its starting value (so a lobe cannot fire less and amplify the read-out)
    ACTRAMP, RBOUND = int(E('ACTRAMP', '0')), int(E('RBOUND', '0'))
    if E('INIT', ''): lobe.load_state_dict(torch.load(f"{HERE}/runs/mem_{school}_{cell}_{seed}{E('INIT')}.pt", map_location=DEV, weights_only=False)['state']); D = 100
    r0 = float(lobe.out.weight[:2].norm())
    cfg0 = dict(ni=NI, no=NO, nomem=NOMEM, act=ACT, actramp=int(E('ACTRAMP', '0')), rbound=int(E('RBOUND', '0')), init=E('INIT', ''))
    cfg = dict(school=school, cell=cell, seed=seed, n=n, steps=steps, noise=noise, nparams=sum(p.numel() for p in lobe.parameters()), device=DEV, **cfg0); print(json.dumps(cfg), flush=True)
    for it in range(steps + 1):
        ACT_NOW[0] = ACT * (min(1.0, it / ACTRAMP) if ACTRAMP else 1.0)
        loss, acc, _ = episode(lobe, school, 128, D, noise)
        if it % 250 == 0: hist.append(dict(step=it, silence_s=D / 10, right=acc, activity=ENERGY_LAST[0], readout_norm=float(lobe.out.weight[:2].norm()))); print(f'step {it:5d}  silences up to {D / 10:4.1f} s  right {acc:4.0%}  activity {ENERGY_LAST[0]:.3f}  cost now {ACT_NOW[0]:.3f}  {time.time() - t0:5.0f}s', flush=True)
        if it == steps: break
        opt.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_(lobe.parameters(), 1.0); opt.step(); streak = streak + 1 if acc >= 0.95 else 0
        if RBOUND:
            with torch.no_grad():
                nw = lobe.out.weight[:2].norm()
                if nw > r0: lobe.out.weight[:2] *= r0 / nw
        if streak >= 20 and D < 100: D = min(100, int(D * 1.5) + 1); streak = 0
    out = dict(longest_trained_s=D / 10)
    with torch.no_grad():
        for mult in (1, 2, 4, 8): out[f'right_at_{mult}x'] = float(np.mean([episode(lobe, school, 500, D * mult, 0.0, sample=False)[1] for _ in range(4)]))
        if school == 'bandit':
            out['right_16_choices'] = float(np.mean([episode(lobe, school, 500, D, 0.0, trials=16, sample=False)[1] for _ in range(4)]))
            out['right_by_choice'] = np.mean([episode(lobe, school, 500, D, 0.0, sample=False)[2] for _ in range(4)], 0).round(3).tolist()
        k = episode(lobe, school, 64, D, 0.0, sample=False, keep=True)[2]; H, side = k[0], k[1]; last = H[:, -1].numpy(); a, b = last[side.numpy() == 0], last[side.numpy() == 1]
        dp = np.abs(a.mean(0) - b.mean(0)) / (np.sqrt((a.var(0) + b.var(0)) / 2) + 1e-6); out['units_that_tell_the_sides_apart_at_the_end'] = int((dp > 2).sum()); out['unit_separation'] = np.sort(dp)[::-1].round(1).tolist()
        if cell != 'gate': out['leak'] = torch.sigmoid(lobe.leak).detach().cpu().numpy().round(3).tolist()
        episode(lobe, school, 500, D, 0.0, sample=False); out['mean_activity'] = ENERGY_LAST[0]; out['readout_weight_norm'] = float(lobe.out.weight[:2].norm())   # REVIEW 2026-12-04 15:10 #3: a lobe could fire less and scale up its read-out
        if cell == 'ring': out['lesion_by_position'] = lesion_by_position(lobe, school, D); out['harmless_positions'] = int(sum(a > 0.95 for a in out['lesion_by_position']))
    torch.save(dict(state=lobe.state_dict(), cfg=cfg, traces=H.numpy().astype(np.float32), sides=side.numpy()), f'{HERE}/runs/{name}.pt')
    json.dump(dict(config=cfg, history=hist, test=out, seconds=round(time.time() - t0)), open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    print(f"--- {name}: trained up to {out['longest_trained_s']:.1f} s; right at 1x / 2x / 4x / 8x the silence: " + ' / '.join(f"{out[f'right_at_{m}x']:.0%}" for m in (1, 2, 4, 8))
          + (f"; 16 choices {out['right_16_choices']:.0%}; by choice {out['right_by_choice']}" if school == 'bandit' else '') + f"; units telling the sides apart {out['units_that_tell_the_sides_apart_at_the_end']} of {n}; mean activity {out['mean_activity']:.3f}; read-out weight norm {out['readout_weight_norm']:.2f}" + (f"; harmless lesion positions {out['harmless_positions']} of {n}" if cell == 'ring' else '') + f"; {time.time() - t0:.0f}s", flush=True)


if __name__ == '__main__':
    main()
