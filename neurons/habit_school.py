"""HABITUATION school (cognition backlog rung 2): stop reacting to a harmless repeated stimulus, still react to new ones, and recover after
a rest. First test of plastic links (neurons/plastic.py): reading and writing in one act.

World: a ring of N columns (the vision eye ring: neurons/typed.TypedRing, one shared untyped part, averaged links, density 0.5-3x with
jitter 0.05). Each column has C = 2 sensor channels: two KINDS of touch (say, a puff and a prod). A stimulus = (kind, place): a bump 0.6
column wide at an angle, on for PON ticks, then a gap. Places are 2-3 angles at least 100 degrees apart (random rotation per episode).
Episode: a stream of pulses; each pulse picks one of the stimuli in play (the main one most often), sometimes a long rest (40-80 ticks).

Teacher (the classic habituation model, used only as the target): every (kind, place) keeps a count n; at each of its pulses n += 1 after
the pulse, and n fades as exp(-dt / TAUR) between pulses. Target response to a pulse: a bump at its place, height exp(-n / TAUH), on
ticks on+1 .. on+PON; zero elsewhere (ticks right after a pulse are not scored).

Stages (mini schools that compound):
  STAGE=startle  HAB=0: the part learns to REPORT any touch (bump at its place, height 1). No plasticity. Frozen and shelved.
  STAGE=rule     the startle part frozen; only the plasticity constants learn (ARM=links: 5 numbers on the input links; ARM=adapt: 3 numbers,
                 adapting points = neuron fatigue, the control; ARM=none: nothing learns, the frozen part scored as is).
  STAGE=joint    part + link rule from scratch (ARM=links), to see whether stacking costs anything.
  SEED=1 STAGE=startle python neurons/habit_school.py ; SEED=1 STAGE=rule ARM=links BASE=startle_s1 python neurons/habit_school.py
  python neurons/habit_school.py probe <run>   -> the fixed probe protocol at every N / density (also run at the end of training)
"""
import os, sys, json, time, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import typed as TY, plastic as PL
torch.set_num_threads(int(os.environ.get('THREADS', '1')))
E = lambda k, d: type(d)(os.environ.get(k, d))
SEED, STAGE, ARM, BASE = E('SEED', 1), E('STAGE', 'startle'), E('ARM', 'links'), E('BASE', '')
STEPS, CURR, LR, BATCH, TAG = E('STEPS', 1500), E('CURR', 300), E('LR', 0.01), E('BATCH', 16), E('TAG', '')
NS = [int(v) for v in os.environ.get('NS', '12,16').split(',')]
MS = [float(v) for v in os.environ.get('MS', '0.5,0.75,1,2,3').split(',')]
C, PON, T, SIG = 2, 3, 160, 0.6
TAUH, TAUR = E('TAUH', 2.0), E('TAUR', 50.0)
HAB = E('HAB', 0 if STAGE == 'startle' else 1)
ONEKIND = E('ONEKIND', 0)      # control: every training stimulus is kind 0 (so a rule never has to keep the two kinds apart)
os.makedirs(f'{HERE}/runs', exist_ok=True); os.makedirs(f'{HERE}/results', exist_ok=True)


def bump(ang, N):
    ph = 2 * math.pi * np.arange(N) / N; d = np.remainder(ph - ang + np.pi, 2 * np.pi) - np.pi
    return np.exp(-(d / (2 * math.pi / N)) ** 2 / (2 * SIG ** 2))


def target_height(n): return math.exp(-n / TAUH) if HAB else 1.0


def render(events, N, T):
    """events: list of (t_on, kind, angle) -> X [T, N, C], Y [T, N] target, M [T] scored mask, info [(t_on, kind, place_id, angle, height)]"""
    X = np.zeros((T, N, C), np.float32); Y = np.zeros((T, N), np.float32); M = np.ones(T, np.float32); count = {}; last = {}; info = []
    for (t, k, pid, a) in events:
        key = (k, pid); n = count.get(key, 0.0) * math.exp(-(t - last.get(key, t)) / TAUR); h = target_height(n)
        b = bump(a, N); X[t:t + PON, :, k] = b
        Y[t + 1:t + 1 + PON] = h * b; M[t + 1 + PON:t + 4 + PON] = 0; M[t] = 0
        info.append((t, k, pid, a, h)); count[key] = n + 1; last[key] = t
    return X, Y, M[:T], info


def episode(N, rng, T=T):
    """random stream: 2-3 stimuli in play (one main), pulses every PON + 3..10 ticks, sometimes a rest of 40-80 ticks"""
    npl = int(rng.integers(2, 4)); off = rng.uniform(0, 2 * np.pi); places = [off + 2 * np.pi * i / npl for i in range(npl)]
    stims = [(int(rng.integers(0, C)), 0)]                                  # main: (kind, place id)
    if ONEKIND: stims = [(0, 0), (0, 1), (0, int(rng.integers(1, npl)))]
    while len(stims) < 3:
        s = (int(rng.integers(0, C)), int(rng.integers(0, npl)))
        if s not in stims: stims.append(s)
    w = np.array([0.7, 0.15, 0.15]); ev = []; t = int(rng.integers(2, 8))
    while t < T - PON - 4:
        if rng.random() < 0.06: t += int(rng.integers(40, 80)); continue
        k, pid = stims[int(rng.choice(3, p=w))]; ev.append((t, k, pid, places[pid])); t += PON + int(rng.integers(3, 11))
    return ev


def batch(B, N, rng):
    Xs, Ys, Ms = zip(*[render(episode(N, rng), N, T)[:3] for _ in range(B)])
    return torch.tensor(np.stack(Xs)), torch.tensor(np.stack(Ys)), torch.tensor(np.stack(Ms))


def make(p, N, m, rng, B, rule, adapt): return PL.PlasticRing(p, N, m, rng, B, rule=rule, adapt=adapt)


def run(ring, X, noise=0.0):
    return torch.stack([ring.step(X[:, t], noise) for t in range(X.shape[1])], 1)


def load_base(name):
    q = torch.load(f'{HERE}/runs/{name}.pt'); return {k: v for k, v in q.items() if not k.startswith('rule_') and not k.startswith('adapt_')}


# ---------------------------------------------------------------- probe protocol (fixed, fresh angles): the hallmarks of habituation
def probe_events(N, rng, gap=6, reps=10, rest=80):
    """S0 x reps (gap), then OTHER KIND same place, then SAME KIND other place, then S0 again, then a rest, then S0.
    -> events, and the index of each probe in the list"""
    a0 = rng.uniform(0, 2 * np.pi); k0 = int(rng.integers(0, C)); ev = []; t = 4
    for i in range(reps): ev.append((t, k0, 0, a0)); t += PON + gap
    t += 6; ev.append((t, 1 - k0, 0, a0)); t += PON + 12
    ev.append((t, k0, 1, a0 + np.pi)); t += PON + 12
    ev.append((t, k0, 0, a0)); t += PON + rest
    ev.append((t, k0, 0, a0)); T = t + PON + 6
    return ev, T, dict(first=0, tenth=reps - 1, kind=reps, place=reps + 1, again=reps + 2, rested=reps + 3)


def response(o, t, a, N):
    """height of the read-out bump at angle a on ticks t+1..t+PON (projection onto the unit bump), o [T, N]"""
    u = torch.tensor(bump(a, N), dtype=torch.float32); return float((o[t + 1:t + 1 + PON] @ u).mean() / (u @ u))


@torch.no_grad()
def probe(p, rule, adapt, N, m, seed, B=24):
    rng = np.random.default_rng(seed); rows = []; fit = []
    for b in range(B):
        ev, Tp, ix = probe_events(N, rng); X, Y, M, info = render(ev, N, Tp)
        ring = make(p, N, m, np.random.default_rng(seed * 100 + b), 1, rule, adapt)
        o = run(ring, torch.tensor(X)[None])[0]; r = [response(o, t, a, N) for (t, k, pid, a) in ev]
        rows.append({k: r[i] for k, i in ix.items()})
        fit.append(np.mean([(r[i] - info[i][4]) ** 2 for i in range(len(r))]))
    mu = {k: float(np.mean([row[k] for row in rows])) for k in rows[0]}; r1 = max(mu['first'], 1e-3)
    out = {k: round(v / r1, 3) for k, v in mu.items() if k != 'first'}; out['r1'] = round(mu['first'], 3); out['rmse_vs_teacher'] = round(float(np.sqrt(np.mean(fit))), 3)
    out['pass'] = bool(out['tenth'] <= 0.35 and out['kind'] >= 0.7 and out['place'] >= 0.7 and out['rested'] >= 0.6 and out['r1'] >= 0.5)
    return out


def probe_all(p, rule, adapt, name):
    sc = {}
    for N in (12, 16, 24):
        for m in (0.5, 1.0, 2.0, 3.0):
            if N != 16 and m not in (1.0, 0.5): continue
            sc[f'N{N}_m{m:g}'] = probe(p, rule, adapt, N, m, 4242 + N); print(f'{name} probe N {N} m {m}: {sc[f"N{N}_m{m:g}"]}', flush=True)
    return sc


def name_of():
    if STAGE == 'startle': return f'startle{TAG}_s{SEED}'
    if STAGE == 'rule': return f'habit_{ARM}_on_{BASE}{TAG}_s{SEED}'
    return f'habit_joint_{ARM}{TAG}_s{SEED}'


def save(name, p, rule, adapt):
    q = dict(p)
    if rule is not None: q.update({f'rule_{k}': v.detach() for k, v in rule.state_dict().items()})
    if adapt is not None: q.update({f'adapt_{k}': v.detach() for k, v in adapt.state_dict().items()})
    torch.save(q, f'{HERE}/runs/{name}.pt')


def load_mods(name):
    q = torch.load(f'{HERE}/runs/{name}.pt'); rule = adapt = None
    if any(k.startswith('rule_') for k in q): rule = PL.Rule(); rule.load_state_dict({k[5:]: v for k, v in q.items() if k.startswith('rule_')})
    if any(k.startswith('adapt_') for k in q): adapt = PL.Adapt(); adapt.load_state_dict({k[6:]: v for k, v in q.items() if k.startswith('adapt_')})
    return load_base(name), rule, adapt


def main():
    if sys.argv[1:2] == ['probe']:
        name = sys.argv[2]; p, rule, adapt = load_mods(name); sc = probe_all(p, rule, adapt, name)
        json.dump(sc, open(f'{HERE}/results/{name}_probe.json', 'w'), indent=1); return
    torch.manual_seed(SEED); rng = np.random.default_rng(SEED + 77); name = name_of()
    part = rule = adapt = None; mods = []
    if STAGE in ('startle', 'joint'):
        part = TY.TypedPart(SEED, C, 0, 'pool', 1.0); mods.append(part)
    else:
        p_fixed = load_base(BASE)
    if STAGE in ('rule', 'joint') and ARM == 'links': rule = PL.Rule(); mods.append(rule)
    if STAGE in ('rule', 'joint') and ARM == 'adapt': adapt = PL.Adapt(); mods.append(adapt)
    params = [q for mod in mods for q in mod.parameters()]
    opt = torch.optim.Adam(params, lr=LR) if params else None; t0 = time.time(); hist = []
    for step in range(1, (STEPS if params else 0) + 1):
        N = int(rng.choice(NS)); m = 1.0 if (step <= CURR and part is not None) else float(rng.choice(MS))
        X, Y, M = batch(BATCH, N, rng); p = part.params() if part is not None else p_fixed
        o = run(make(p, N, m, rng, BATCH, rule, adapt), X, TY.W2.NOISE)
        loss = (((o - Y) ** 2).mean(-1) * M).sum() / (M.sum() + 1e-9)
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(params, 1.0); opt.step()
        if step % 50 == 0 or step == 1:
            extra = rule.describe() if rule is not None else (adapt.describe() if adapt is not None else {})
            hist.append(dict(step=step, N=N, m=m, loss=round(loss.item(), 5), **extra))
            print(f'{name} step {step} N {N} m {m} loss {loss.item():.5f} {extra} {time.time() - t0:.0f}s', flush=True)
        if step % 250 == 0: save(name, part.params(True) if part is not None else p_fixed, rule, adapt)
    p = part.params(True) if part is not None else p_fixed; save(name, p, rule, adapt)
    sc = probe_all(p, rule, adapt, name)
    json.dump(dict(name=name, env=dict(SEED=SEED, STAGE=STAGE, ARM=ARM, BASE=BASE, STEPS=STEPS, CURR=CURR, LR=LR, HAB=HAB, TAUH=TAUH, TAUR=TAUR, NS=NS, MS=MS),
                   rule=rule.describe() if rule is not None else None, adapt=adapt.describe() if adapt is not None else None,
                   hist=hist, probe=sc, minutes=round((time.time() - t0) / 60, 1)), open(f'{HERE}/results/{name}.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
