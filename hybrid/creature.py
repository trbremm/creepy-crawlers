"""A hybrid brain in a live body: volume senses, body and memory strip, with one attention step (a schooled match part plus a mean).
Log 2026-12-13 15:02 (design and predictions).

World: a nest and 4 food patches at bearings 0, 90, 180, 270 degrees (radius 1). An episode is 16 trials with a fresh random pairing of
4 cue tokens to the patches. Every trial starts at the nest facing east. A cue is shown. Lit trials (the first 4, one per cue): the eye sees
the food and steers to it. Dark trials: the creature heads for the patch it recalls. At the end of every trial the food's bearing is shown
and the strip is written: one slice per trial holding the cue (cue ring) and the food bearing (bearing ring), each through the field port.
Body: point, speed 0.08 per tick, turns toward the wanted bearing by at most 25 degrees per tick plus 8 degrees of noise, 30 ticks.
Success: within 0.2 of the right patch before reaching another. Scaffolds (hand): the eye's bearing, path integration (the creature knows where it is relative to the nest, so in the dark it
steers to the remembered place), the reveal, the steering gain.

The strip: 16 slices, each two rings of 16m points (cue, bearing), density-averaged Gaussian links of width 0.6 rad from slice to slice
(L102), read by the port as arrows. Transport shrinks each arrow a little per hop: the strip's own fading.
Recall arms (dark trials):
  H        weights from the schooled match part (hybrid/results/match_s<seed>.json) on its own ring at the same density, x arrow lengths
           ('fade': the strip's fading counts) or on unit arrows ('flat'); answer = weighted mean of value directions
  E        exact attention on exact arrows, exp(8 (q.k - 1)) (a transformer with no position code)
  Ed       E times 0.8 ** lag (a transformer with a distance penalty, like ALiBi)
  H_fade4  as H_fade with the fading raised to the 4th power (added after the first reversal run)
  H_first  the newest match wins: scan from the now end, latch on the first slice whose match passes 0.5 (added after the first
           reversal run; costs one tick per slice scanned, L08)
  L        local only: hears only the last slice (one hop)
  N        no memory: a random patch
Reversal (REV=1): after trial 10 two cues swap patches; trials 11-12 show them lit; trials 13-14 test them in the dark, 15 another cue.
  python hybrid/creature.py          -> hybrid/results/creature.json
  REV=1 python hybrid/creature.py    -> hybrid/results/creature_rev.json"""
import os, sys, json, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'tensorvol'))
import product as PR, induction as IN

IN.WIDTH, IN.CUT = 0.6, 2.4
S, TRIALS, NCUE, SPEED, TURN, NOISE, TICKS, HIT = 16, 16, 4, 0.08, np.radians(25), np.radians(8), 30, 0.2
PATCH = np.array([[np.cos(a), np.sin(a)] for a in np.arange(4) * np.pi / 2])
REV = int(os.environ.get('REV', '0'))


def unit(v): return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
def arrow(a): return np.array([np.cos(a), np.sin(a)])


def load_match(seed):
    d = json.load(open(f'{HERE}/results/match_s{seed}.json')); net = PR.Ring(4, 0, (0, 1, 2), np.random.default_rng(0), 4)
    net.P = {k: np.array(v) for k, v in d['P'].items()}; return net


def ring(m, how, rng):
    n = max(2, int(round(16 * m))); th = rng.uniform(0, 2 * np.pi) + 2 * np.pi * np.arange(n) / n
    return th + (0.08 * rng.standard_normal(n) if how == 'jit' else 0)


def walk(bearing, rng, target):
    """the body: walk from the nest toward a wanted bearing (None: the eye sees the food, steer to it each tick)"""
    p = np.zeros(2); h = 0.0
    for t in range(TICKS):
        goal = PATCH[target] if bearing is None else arrow(bearing)   # dark: the remembered place, kept by path integration (scaffold)
        want = np.arctan2(*(goal - p)[::-1])
        err = np.angle(np.exp(1j * (want - h))); h += np.clip(err, -TURN, TURN) + NOISE * rng.standard_normal()
        p = p + SPEED * arrow(h); d = np.linalg.norm(PATCH - p, axis=1)
        if d.min() < HIT: return int(np.argmin(d)) == target
    return False


def episode(arm, m, how, net, rng):
    pair = rng.permutation(4)                                   # cue c -> patch pair[c]
    cues = list(rng.permutation(4)) + list(rng.integers(4, size=TRIALS - 4))
    swap = None
    if REV:
        swap = rng.choice(4, 2, replace=False); other = [c for c in range(4) if c not in swap]
        cues = cues[:11] + list(rng.permutation(swap)) + list(rng.permutation(swap)) + [int(rng.choice(other))]
    srng = np.random.default_rng(rng.integers(1 << 30))
    Mc = IN.maps_from_rings([ring(m, how, srng) for _ in range(S)]); Mb = IN.maps_from_rings([ring(m, how, srng) for _ in range(S)])
    cue_ang = 2 * np.pi * np.arange(NCUE) / NCUE + 0.3          # cue tokens as arrows on the cue ring
    mem = []                                                     # (cue, patch) of past trials, newest first
    out = []
    for t, c in enumerate(cues):
        if REV and t == 11: pair[swap[0]], pair[swap[1]] = pair[swap[1]], pair[swap[0]]
        lit = t < 4 or (REV and t in (11, 12))
        bearing = None
        if not lit:
            bearing = recall(arm, c, mem, cue_ang, Mc, Mb, m, how, net, rng)
        ok = walk(bearing, rng, pair[c])
        out.append(dict(t=t, lit=lit, ok=ok, swapped=bool(REV and t >= 13 and c in swap)))
        mem.insert(0, (c, pair[c])); mem = mem[:S - 1]
    return out


def recall(arm, c, mem, cue_ang, Mc, Mb, m, how, net, rng):
    if arm == 'N' or not mem: return np.pi / 2 * rng.integers(4)
    lags = np.arange(1, len(mem) + 1)
    ku = np.array([arrow(cue_ang[k]) for k, _ in mem]); vu = np.array([arrow(np.pi / 2 * p) for _, p in mem]); qu = arrow(cue_ang[c])
    if arm in ('E', 'Ed'):
        w = np.exp(8 * (ku @ qu - 1)); v = vu
        if arm == 'Ed': w = w * 0.8 ** lags
    else:
        k = np.einsum('sij,sj->si', Mc[lags], ku); v = unit(np.einsum('sij,sj->si', Mb[lags], vu)); q = unit(Mc[0] @ qu)
        if arm == 'L': k, v, lags = k[:1], v[:1], lags[:1]
        th = ring(m, how, rng)                                   # the match part's own ring draw
        x = np.concatenate([np.repeat(q[None], len(k), 0), unit(k)], 1)
        w = np.clip(net.forward(x, th)[0], 0, None)
        if arm.startswith('H_fade'):
            pw = float(arm[6:] or 1)                              # H_fade4: the fading raised to the 4th power (steeper forgetting)
            w = w * (np.linalg.norm(k, axis=1) / np.linalg.norm(Mc[1] @ qu)) ** pw
        if arm == 'H_first':                                     # the newest match wins: a search travelling from the now end latches on
            hit = np.nonzero(w > 0.5)[0]                         # the first slice whose match passes 0.5 (arrival order = recency)
            if not len(hit): return np.pi / 2 * rng.integers(4)
            o = v[hit[0]]; return float(np.arctan2(o[1], o[0]))
    if w.sum() < 1e-3: return np.pi / 2 * rng.integers(4)
    o = (w[:, None] * v).sum(0); return float(np.arctan2(o[1], o[0]))


def main():
    eps = int(os.environ.get('EPISODES', '200')); rows = []; t0 = time.time()
    arms = os.environ.get('ARMS', 'E,Ed,H_flat,H_fade,L,N').split(',')
    for seed in (1, 2, 3):
        net = load_match(seed)
        for arm in arms:
            cells = [(None, None)] if arm in ('E', 'Ed', 'N') else [(m, how) for how in ('even', 'jit') for m in (0.5, 1, 2, 3)]
            if arm in ('E', 'Ed', 'N') and seed > 1: continue      # no volume in these arms: one run
            for m, how in cells:
                rng = np.random.default_rng(seed * 1000 + int(10 * (m or 0)) + (7 if how == 'jit' else 0))
                res = [r for _ in range(eps) for r in episode(arm, m or 1, how or 'even', net, rng)]
                dark = [r['ok'] for r in res if not r['lit']]; lit = [r['ok'] for r in res if r['lit']]
                row = dict(arm=arm, seed=seed if arm not in ('E', 'Ed', 'N') else None, m=m, how=how, dark=round(float(np.mean(dark)), 3),
                           lit=round(float(np.mean(lit)), 3), n_dark=len(dark))
                if REV:
                    sw = [r['ok'] for r in res if r['swapped']]; pre = [r['ok'] for r in res if not r['lit'] and r['t'] <= 10]
                    row.update(swapped_after=round(float(np.mean(sw)), 3), dark_before=round(float(np.mean(pre)), 3), n_swapped=len(sw))
                rows.append(row); print(json.dumps(row), f'{time.time() - t0:.0f}s', flush=True)
    out = f'{HERE}/results/creature{"_rev" if REV else ""}{os.environ.get("TAG", "")}.json'
    json.dump(dict(episodes=eps, rev=REV, rows=rows), open(out, 'w'), indent=1); print('wrote', out)


if __name__ == '__main__':
    main()
