"""BOLT tap ear schooled on the hardest ear first (toddler principle; log 2026-12-12 21:35).

A stationary accelerometer twin with a difficulty ladder d in [0, 1] (report interval, noise, jitter, dropouts, drift, tilt,
weak taps, a slow rock of the ball) and a learned tap ear: a field part over directions on the sphere. Every point hears the
projection of the deviation from the quiet median in units of the ball's own quiet noise, runs one shared GRU rule with the
mean of its neighbours' states, and the mean over points says "a tap just arrived". A fixed rhythm stage R (the gap rule of
docs/bolt/taps.js, a named scaffold) turns pulse times into follow / stop.

   python sphero/tapear.py train ARM SEED OUT.pt        ARM in hard, easy, mix, hardraw
   python sphero/tapear.py exam OUT.json MODEL.pt...    fresh worlds, 5 levels, 8/16/32/48 points
   python sphero/tapear.py dump OUT.json                the exam recordings, for node sphero/tapear-baseline.cjs
   python sphero/tapear.py place QUIET.jsonl [TAPS.jsonl] where a real recording sits on the ladder (floor trials)
   python sphero/tapear.py hear MODEL.pt REC.jsonl      a frozen ear on a real recording: pulse times and goal
   python sphero/tapear.py export WEIGHTS.js FIXTURE.json NAME=MODEL.pt...   browser weights + Python replay fixture

The world parameters are generic guesses, not BOLT measurements: the floor trials (sphero/FLOOR_TRIALS.md) must measure them.
"""
import json
import math
import sys
import time

import numpy as np
import torch
from torch import nn

CLASSES = ('quiet', 'single', 'quick', 'spaced', 'step', 'hum')
GOAL = {'quiet': 'listen', 'single': 'listen', 'quick': 'follow', 'spaced': 'stop', 'step': 'listen', 'hum': 'listen'}
DURATION, GRID = 4.2, 0.001
EASY = dict(dt=.02, noise=.002, jitter=0., drop=0., drift=0., tilt=3., amp_lo=.3, amp_hi=1.2, rock_tau=.08, rock=.03)
HARD = dict(dt=.10, noise=.004, jitter=.25, drop=.06, drift=.004, tilt=25., amp_lo=.12, amp_hi=.6, rock_tau=.35, rock=.35)
ARMS = {'hard': (.75, 1.), 'easy': (0., .25), 'mix': (0., 1.), 'hardraw': (.75, 1.), 'idle': (.75, 1.)}
CLOCK_HZ = 2.5     # idle arm: the ear's own steady rhythm (below the slowest sampling's Nyquist rate)
LEVELS = (0., .25, .5, .75, 1.)
POINTS = (8, 16, 32, 48)
SEEDS = (11, 29, 47)
RAW_UNIT = .01      # g, the fixed unit of the hardraw control
REFRACTORY = .12


def params(d, rng):
    p = {k: EASY[k] + d * (HARD[k] - EASY[k]) for k in EASY}
    for k in ('noise', 'drift', 'tilt', 'amp_lo', 'amp_hi', 'rock_tau', 'rock'):
        p[k] *= math.exp(rng.normal(0, .1))
    p['dt'] *= math.exp(rng.uniform(-.05, .05))
    return p


def rotation(rng, tilt_deg):
    """sensor frame: random yaw, then a tilt of up to tilt_deg about a random horizontal axis"""
    yaw = rng.uniform(0, 2 * math.pi)
    a = math.radians(rng.uniform(0, tilt_deg)); ax = rng.uniform(0, 2 * math.pi)
    k = np.array([math.cos(ax), math.sin(ax), 0.])
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    R = np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K
    Z = np.array([[math.cos(yaw), -math.sin(yaw), 0], [math.sin(yaw), math.cos(yaw), 0], [0, 0, 1]])
    return R @ Z


def unit(v):
    return v / np.linalg.norm(v)


def record(kind, d, rng, gap=None):
    """one stationary recording: host times, accelerometer rows (g, sensor frame), true tap times, params"""
    p = params(d, rng)
    t = np.arange(0, DURATION, GRID)
    world = np.zeros((len(t), 3)); world[:, 2] = 1.0
    taps = []
    if kind == 'single':
        taps = [rng.uniform(1.3, 2.6)]
    elif kind == 'quick':
        taps = [rng.uniform(1.3, 2.0)]; g = rng.uniform(.22, .40); taps.append(taps[0] + (g if gap is None else gap))
    elif kind == 'spaced':
        taps = [rng.uniform(1.3, 1.9)]; taps.append(taps[0] + rng.uniform(.72, 1.0))
    base = math.exp(rng.uniform(math.log(p['amp_lo']), math.log(p['amp_hi'])))
    for i, T in enumerate(taps):
        A = base * (math.exp(rng.uniform(math.log(.6), math.log(1.6))) if i else 1)
        s = t - T; on = s >= 0; s = s[on]
        ring = unit(np.array([0, 0, 1.]) + .3 * rng.normal(size=3))
        fr, tr = rng.uniform(25, 60), rng.uniform(.008, .03)
        world[on] += np.outer(A * np.exp(-s / tr) * np.sin(2 * math.pi * fr * s), ring)
        ang = rng.uniform(0, 2 * math.pi); rock = np.array([math.cos(ang), math.sin(ang), 0])
        fk, tk = rng.uniform(2.5, 6), p['rock_tau'] * math.exp(rng.normal(0, .15))
        world[on] += np.outer(A * p['rock'] * rng.uniform(.5, 1.5) * np.exp(-s / tk) * np.sin(2 * math.pi * fk * s), rock)
    if kind == 'step':
        T, dur = rng.uniform(1.3, 2.4), rng.uniform(.2, .6)
        ang = math.radians(rng.uniform(2, 8)); az = rng.uniform(0, 2 * math.pi)
        x = np.clip((t - T) / dur, 0, 1); x = x * x * (3 - 2 * x)
        world[:, 0] += math.sin(ang) * math.cos(az) * x; world[:, 1] += math.sin(ang) * math.sin(az) * x
        world[:, 2] -= (1 - math.cos(ang)) * x
    if kind == 'hum':
        T, dur, f = rng.uniform(1.4, 2.0), rng.uniform(1.5, 2.2), rng.uniform(8, 12)
        env = np.clip(np.minimum(t - T, T + dur - t) / .1, 0, 1)
        world += np.outer(rng.uniform(3, 8) * p['noise'] * env * np.sin(2 * math.pi * f * t), unit(rng.normal(size=3)))
    sensor = world @ rotation(rng, p['tilt'])            # rows in the sensor frame
    tau = p['dt'] / 3; alpha = GRID / (tau + GRID)        # sensor low-pass, one pole at the report rate
    ker = alpha * (1 - alpha) ** np.arange(int(8 * tau / GRID) + 1)   # the same one-pole filter as a truncated kernel
    pad = np.concatenate([np.repeat(sensor[:1], len(ker) - 1, 0), sensor])
    filt = np.stack([np.convolve(pad[:, j], ker, 'valid') for j in range(3)], 1) / ker.sum()
    dt = p['dt']; true_t = np.arange(rng.uniform(0, dt), DURATION, dt)
    idx = np.minimum((true_t / GRID).astype(int), len(t) - 1)
    rows = filt[idx]
    slope = rng.normal(0, p['drift'], 3) / DURATION
    sway = p['drift'] * rng.uniform(.3, 1) * np.sin(2 * math.pi * rng.uniform(.3, 1) * true_t[:, None] + rng.uniform(0, 6.3, 3))
    rows = rows + slope * true_t[:, None] + sway + rng.normal(0, p['noise'], rows.shape)
    host = true_t + np.abs(rng.normal(0, p['jitter'] * dt, len(true_t)))
    for i in range(1, len(host)):
        host[i] = max(host[i], host[i - 1] + .1 * dt)
    keep = rng.random(len(host)) >= p['drop']; keep[:3] = True
    return {'kind': kind, 'goal': GOAL[kind], 'd': d, 'params': p, 'taps': taps,
            'true_t': true_t[keep], 't': host[keep], 'acc': rows[keep]}


def own_units(rec, raw=False):
    """deviation from the quiet-second median, in units of the ball's own quiet noise (raw: fixed g units)"""
    t, a = rec['t'], rec['acc']
    quiet = t - t[0] < 1
    dev = a - np.median(a[quiet], 0)
    s = RAW_UNIT if raw else max(1e-4, float(np.median(np.linalg.norm(dev[quiet], axis=1))))
    dt = np.diff(t, prepend=t[0] - (t[1] - t[0]))
    return dev / s, dt, quiet


def target(rec):
    win = max(.06, 1.5 * rec['params']['dt'])
    y = np.zeros(len(rec['t']))
    for T in rec['taps']:
        y[(rec['true_t'] - T >= 0) & (rec['true_t'] - T <= win)] = 1
    return y


def sphere(n, rng, jitter=.05):
    i = np.arange(n) + .5
    z = 1 - 2 * i / n; r = np.sqrt(1 - z * z); ph = math.pi * (1 + 5 ** .5) * i
    v = np.stack([r * np.cos(ph), r * np.sin(ph), z], 1)
    q = np.linalg.qr(rng.normal(size=(3, 3)))[0]
    v = v @ q
    if n != 16:
        v = v + rng.normal(0, jitter, v.shape)
    return torch.tensor(v / np.linalg.norm(v, axis=1, keepdims=True), dtype=torch.float32)


class Ear(nn.Module):
    """field over directions: one shared GRU rule per point, neighbours averaged, readout averaged"""

    def __init__(self, H=12, idle=False):
        super().__init__()
        self.H, self.idle = H, idle
        self.cell = nn.GRUCell(3 + H + 2 * idle, H)
        self.out = nn.Linear(H, 1)

    def forward(self, x, dt, dirs):
        B, T, _ = x.shape; N = len(dirs); H = self.H
        u = torch.asinh((x @ dirs.T) / 2)                                      # B T N
        cos = dirs @ dirs.T
        W = torch.exp((cos - 1) / .3); W = W / W.sum(1, keepdim=True)         # neighbour mean, any density
        h = x.new_zeros(B, N, H); logits = []
        phase = torch.cumsum(dt, 1) * (2 * math.pi * CLOCK_HZ)
        for k in range(T):
            m = torch.einsum('ij,bjh->bih', W, h)
            parts = [u[:, k, :, None], u[:, k, :, None].abs(), (dt[:, k, None, None] / .1).expand(B, N, 1), m]
            if self.idle:   # a steady rhythm every point receives; a knock should show as its interruption
                parts.append(torch.stack([phase[:, k].cos(), phase[:, k].sin()], -1)[:, None, :].expand(B, N, 2))
            inp = torch.cat(parts, -1)
            h = self.cell(inp.reshape(B * N, -1), h.reshape(B * N, H)).view(B, N, H)
            logits.append(self.out(h).squeeze(-1).mean(1))
        return torch.stack(logits, 1)


def batch_tensors(recs, raw=False):
    T = max(len(r['t']) for r in recs)
    X = np.zeros((len(recs), T, 3), np.float32); D = np.zeros((len(recs), T), np.float32); Y = np.zeros((len(recs), T), np.float32)
    M = np.zeros((len(recs), T), np.float32)
    for i, r in enumerate(recs):
        x, dt, _ = own_units(r, raw); n = len(x)
        X[i, :n] = x; D[i, :n] = dt; Y[i, :n] = target(r); M[i, :n] = 1
        X[i, n:] = x[-1]; D[i, n:] = dt[-1]
    return torch.tensor(X), torch.tensor(D), torch.tensor(Y), torch.tensor(M)


def train(arm, seed, steps=1500, batch=24, log=None):
    torch.manual_seed(seed); rng = np.random.default_rng(seed)
    lo, hi = ARMS[arm]; raw = arm == 'hardraw'
    idle = arm == 'idle'
    ear = Ear(idle=idle); opt = torch.optim.Adam(ear.parameters(), lr=3e-3)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, steps)
    bce = nn.BCEWithLogitsLoss(reduction='none', pos_weight=torch.tensor(4.))
    losses = []; t0 = time.time()
    for step in range(steps):
        d = rng.uniform(lo, hi)
        recs = [record(CLASSES[rng.integers(len(CLASSES))], d, rng) for _ in range(batch)]
        X, D, Y, M = batch_tensors(recs, raw)
        n = 16 if step < steps // 4 else int(rng.choice(POINTS))
        out = ear(X, D, sphere(n, rng))
        loss = (bce(-out, Y) * M).sum() / M.sum() if idle else (bce(out, Y) * M).sum() / M.sum()   # idle: output stays high, dips at a knock
        opt.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_(ear.parameters(), 1.); opt.step(); sched.step()
        if step % 50 == 0 or step + 1 == steps:
            losses.append([step + 1, round(loss.item(), 4)])
            if log:
                print(arm, seed, step + 1, round(loss.item(), 4), f'{time.time() - t0:.0f}s', file=log, flush=True)
    return ear, losses


# ---- reading pulses and rhythm ----
def pulses_from_prob(t, p, thr=.5):
    out, last, above = [], -1e9, False
    for tk, pk in zip(t, p):
        if pk > thr and not above and tk - last >= REFRACTORY:
            out.append(float(tk)); last = tk
        above = pk > thr
    return out


def handwritten_pulses(rec):
    """the pulse stage of docs/bolt/taps.js analyze(), without its data-gap reset"""
    t = rec['t'] - rec['t'][0]; a = rec['acc']; quiet = t < 1
    v = np.linalg.norm(a - np.median(a[quiet], 0), axis=1); noise = v[quiet]; base = np.median(noise)
    thr = max(1e-6, base * 3, base + 8 * np.median(np.abs(noise - base)))
    out, burst = [], None
    for tk, vk in zip(t, v):
        if tk < 1: continue
        if burst and tk - burst['end'] >= .12:
            if burst['end'] - burst['start'] <= .15: out.append(burst['top'][0] + rec['t'][0])
            burst = None
        if vk > thr:
            if not burst: burst = {'start': tk, 'top': (tk, vk)}
            burst['end'] = tk
            if vk > burst['top'][1]: burst['top'] = (tk, vk)
    return out


def rhythm(pulses):
    """stage R: the gap rule of taps.js on pulse times"""
    goal, prev = 'listen', None
    for p in pulses:
        gap = p - prev if prev is not None else math.inf
        cmd = 'follow' if .18 - 1e-9 <= gap <= .46 + 1e-9 else 'stop' if .65 - 1e-9 <= gap <= 1.1 + 1e-9 else None
        if cmd: goal, prev = cmd, None
        else: prev = p
    return goal


def pulse_score(rec, pulses):
    """hits: taps with a pulse within [-0.05, +max(0.15, 2 dt)] s; false: pulses matching no tap"""
    t0 = rec['t'][0] - rec['true_t'][0]
    win = max(.15, 2 * rec['params']['dt'])
    used, hits = set(), 0
    for T in rec['taps']:
        m = [i for i, p in enumerate(pulses) if i not in used and -.05 <= p - t0 - T <= win]
        if m: used.add(m[0]); hits += 1
    return hits, len(pulses) - len(used)


def exam_set(level, n_per=40, seed=9000):
    rng = np.random.default_rng(seed + int(level * 100))
    return [record(k, level, rng) for k in CLASSES for _ in range(n_per)]


def summarize(recs, pulse_lists):
    goals = [rhythm(p) for p in pulse_lists]
    acc = float(np.mean([g == r['goal'] for g, r in zip(goals, recs)]))
    per = {k: float(np.mean([g == r['goal'] for g, r in zip(goals, recs) if r['kind'] == k])) for k in CLASSES}
    sc = [pulse_score(r, p) for r, p in zip(recs, pulse_lists)]
    ntaps = sum(len(r['taps']) for r in recs)
    minutes = sum(r['t'][-1] - r['t'][0] - 1 for r in recs) / 60
    return {'acc': round(acc, 4), 'per_class': per, 'recall': round(sum(h for h, _ in sc) / ntaps, 4),
            'false_per_min': round(sum(f for _, f in sc) / minutes, 3)}


@torch.no_grad()
def ear_pulses(ear, recs, n, rng, raw=False):
    X, D, _, _ = batch_tensors(recs, raw)
    P = torch.sigmoid(ear(X, D, sphere(n, rng))).numpy()
    if ear.idle: P = 1 - P      # a dip of the idling output is the event
    return [pulses_from_prob(r['t'], P[i, :len(r['t'])]) for i, r in enumerate(recs)]


def read_jsonl(path):
    """hardware.py listen format: {event: sample, host_t, raw: {accelerometer: {x, y, z}}} (g)"""
    t, a = [], []
    for line in open(path, encoding='utf-8-sig'):
        if not line.strip(): continue
        row = json.loads(line)
        if row.get('event') != 'sample': continue
        acc = row['raw']['accelerometer']; t.append(row['host_t']); a.append([acc['x'], acc['y'], acc['z']])
    t = np.array(t, float); a = np.array(a, float)
    return {'t': t, 'true_t': t - t[0], 'acc': a, 'taps': [], 'params': {'dt': float(np.median(np.diff(t)))}}


def quiet_measures(q):
    """what the twin guesses about a still ball: interval, jitter, dropouts, noise, drift, tilt"""
    gaps = np.diff(q['t']); dt = float(np.median(gaps))
    a = q['acc']; g = a.mean(0)
    k = np.arange(len(a)); fit = np.polyfit(k, a, 1)                           # per-axis linear drift
    resid = a - (np.outer(k, fit[0]) + fit[1])
    hp = np.diff(a, axis=0) / math.sqrt(2)                                    # white-noise estimate, drift-free
    m = {'interval_s': dt, 'jitter_frac': float(np.percentile(np.abs(gaps - dt), 95) / dt),
         'drop_frac': float(np.mean(gaps > 1.5 * dt)), 'noise_g': float(np.median(np.std(hp, 0))),
         'drift_g': float(np.max(np.abs(fit[0])) * len(a) + np.max(np.std(resid, 0)) - np.median(np.std(hp, 0))),
         'tilt_deg': float(math.degrees(math.acos(min(1, abs(g[2]) / np.linalg.norm(g))))),
         'gravity_g': float(np.linalg.norm(g))}
    return m


def ladder_ends(n=40):
    """the same measures on twin quiet recordings at d = 0 and d = 1, so a real recording maps onto the ladder"""
    rng = np.random.default_rng(4242); out = []
    for d in (0., 1.):
        ms = [quiet_measures(record('quiet', d, rng)) for _ in range(n)]
        e = {k: float(np.mean([x[k] for x in ms])) for k in ('interval_s', 'jitter_frac', 'drop_frac', 'noise_g', 'drift_g', 'tilt_deg')}
        tm = [tap_measures(record('single', d, rng)) for _ in range(n)]
        for k in ('peak_units_median', 'loud_s_median'):
            e[k] = float(np.median([x[k] for x in tm if x[k] is not None]))
        out.append(e)
    return out


def tap_measures(r):
    """loud events (> 4 own-noise units, joined across 2-sample gaps): median peak and how long each stays loud"""
    x, _, quiet = own_units(r); mag = np.linalg.norm(x, axis=1)
    loud = mag > 4; peaks, rings = [], []
    i = int(quiet.sum())
    while i < len(mag):
        if loud[i]:
            j = i
            while j < len(mag) and loud[j:j + 3].any(): j += 1
            peaks.append(float(mag[i:j].max())); rings.append(float(r['t'][min(j, len(mag) - 1)] - r['t'][i])); i = j
        else: i += 1
    return {'events': len(peaks), 'peak_units_median': float(np.median(peaks)) if peaks else None,
            'loud_s_median': float(np.median(rings)) if rings else None}


def place(quiet_path, taps_path=None):
    """where a real stationary recording sits on the twin's ladder, measure by measure"""
    m = quiet_measures(read_jsonl(quiet_path))
    if taps_path:
        r = read_jsonl(taps_path); m.update(tap_measures(r)); m['taps_js_pulses'] = len(handwritten_pulses(r))
    ends = ladder_ends()
    d = {k: round(float(np.clip((m[k] - ends[0][k]) / (ends[1][k] - ends[0][k]), -1, 3)), 2) for k in ends[0] if m.get(k) is not None}
    return {'measured': m, 'ladder_d': d,
            'ends': ends, 'note': 'd = 0 is the easy end and d = 1 the hard end of the twin ladder (same measures on twin recordings); '
                    'd > 1: the real ball is harder than anything schooled; d < 0: easier.'}


def main():
    cmd = sys.argv[1]
    torch.set_num_threads(1)
    if cmd == 'train':
        arm, seed, out = sys.argv[2], int(sys.argv[3]), sys.argv[4]
        steps = int(sys.argv[5]) if len(sys.argv) > 5 else 1500
        ear, losses = train(arm, seed, steps, log=sys.stdout)
        torch.save({'arm': arm, 'seed': seed, 'steps': steps, 'losses': losses, 'state': ear.state_dict()}, out)
    elif cmd == 'exam':
        out, paths = sys.argv[2], sys.argv[3:]
        sets = {lv: exam_set(lv) for lv in LEVELS}
        res = {'levels': list(LEVELS), 'points': list(POINTS), 'n_per_class': 40, 'exam_seed': 9000,
               'handwritten_R': {str(lv): summarize(s, [handwritten_pulses(r) for r in s]) for lv, s in sets.items()},
               'models': []}
        for path in paths:
            ck = torch.load(path); ear = Ear(idle=ck['arm'] == 'idle'); ear.load_state_dict(ck['state']); ear.eval()
            m = {'arm': ck['arm'], 'seed': ck['seed'], 'path': path, 'final_loss': ck['losses'][-1], 'scores': {}}
            for n in POINTS:
                m['scores'][str(n)] = {str(lv): summarize(s, ear_pulses(ear, s, n, np.random.default_rng(700 + n), ck['arm'] == 'hardraw'))
                                       for lv, s in sets.items()}
            res['models'].append(m)
            print(ck['arm'], ck['seed'], [m['scores']['16'][str(lv)]['acc'] for lv in LEVELS], flush=True)
        json.dump(res, open(out, 'x'), indent=1)
    elif cmd == 'place':
        print(json.dumps(place(*sys.argv[2:4]), indent=1))
    elif cmd == 'hear':
        ck = torch.load(sys.argv[2]); ear = Ear(); ear.load_state_dict(ck['state']); ear.eval()
        r = read_jsonl(sys.argv[3]); p = ear_pulses(ear, [r], 16, np.random.default_rng(716), ck['arm'] == 'hardraw')[0]
        print(json.dumps({'pulses_s': [round(x - r['t'][0], 3) for x in p], 'goal': rhythm(p),
                          'taps_js_pulse_stage': [round(x - r['t'][0], 3) for x in handwritten_pulses(r)]}, indent=1))
    elif cmd == 'export':
        out_js, fixture, pairs = sys.argv[2], sys.argv[3], [a.split('=', 1) for a in sys.argv[4:]]
        weights, fx = {}, {'recordings': [], 'ears': {}}
        recs = [record(k, lv, np.random.default_rng(31 + i)) for i, (k, lv) in enumerate([('quick', 0.), ('spaced', .5), ('single', 1.), ('hum', .25)])]
        for r in recs:
            fx['recordings'].append({'kind': r['kind'], 'd': r['d'], 'rows': [{'t': float(t), 'x': float(a[0]), 'y': float(a[1]), 'z': float(a[2])}
                                                                           for t, a in zip(r['t'], r['acc'])]})
        for name, path in pairs:
            ck = torch.load(path); st = ck['state']; ear = Ear(); ear.load_state_dict(st); ear.eval()
            weights[name] = {'arm': ck['arm'], 'seed': ck['seed'], 'steps': ck['steps'], 'H': ear.H,
                             'wih': st['cell.weight_ih'].tolist(), 'whh': st['cell.weight_hh'].tolist(),
                             'bih': st['cell.bias_ih'].tolist(), 'bhh': st['cell.bias_hh'].tolist(),
                             'wout': st['out.weight'][0].tolist(), 'bout': float(st['out.bias'][0])}
            fx['ears'][name] = []
            for n in (8, 16, 48):
                dirs = sphere(n, np.random.default_rng(900 + n))
                for r in recs:
                    X, D, _, _ = batch_tensors([r])
                    with torch.no_grad(): p = torch.sigmoid(ear(X, D, dirs))[0].tolist()
                    fx['ears'][name].append({'points': n, 'dirs': dirs.tolist(), 'p': p})
        with open(out_js, 'w') as f:
            f.write('// Frozen BOLT tap ears from sphero/tapear.py (generated by `python sphero/tapear.py export`).\n')
            f.write('globalThis.TapEarWeights = ' + json.dumps(weights, separators=(',', ':')) + ';\n')
            f.write("if (typeof module !== 'undefined') module.exports = globalThis.TapEarWeights;\n")
        json.dump(fx, open(fixture, 'w'), separators=(',', ':'))
    elif cmd == 'dump':
        out = sys.argv[2]
        data = {str(lv): [{'kind': r['kind'], 'goal': r['goal'],
                           'rows': [{'t': float(t), 'x': float(a[0]), 'y': float(a[1]), 'z': float(a[2])} for t, a in zip(r['t'], r['acc'])]}
                          for r in exam_set(lv)] for lv in LEVELS}
        json.dump(data, open(out, 'x'))


if __name__ == '__main__':
    main()
