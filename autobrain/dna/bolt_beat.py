"""The vote clock behind BOLT's tap ear (log 2026-12-13 1851).

    python autobrain/dna/bolt_beat.py OUT.json

A person knocks a steady rhythm on the simulated BOLT (9 knocks at gap g, each knock off by normal 50 ms, the human
jitter of sphero/tapear_gaps.py). The frozen tap ear (sphero/tapear.py, 'mix' arm, seeds 11/29/47) hears pulse
times on the clean (d=0), in-between (.25) and toddler (1) sensor. Successive pulse gaps, in 50 ms ticks, go into
the compiled clock of autobrain/dna/vote_beat.py (rings 5 and 7: 35 ticks = 1.75 s). A missed knock arrives as a
double gap, an extra pulse as a split one: real stream errors, not modelled noise. Compared: the circuit that copies
the last gap (learn_beat.py, PR 338) and the vote circuit; right = the clock's beat equals round(g / 50 ms)
(and within one tick)."""
import json
import math
import sys
from pathlib import Path

import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "sphero"))
sys.path.insert(0, str(ROOT / "autobrain" / "dna"))
import tapear as T          # noqa: E402
import vote_beat as V       # noqa: E402

TICK = float(__import__("os").environ.get("TICK", "0.05"))   # seconds per clock tick
P, Q = 5, 7
BEATS = (0.25, 0.35, 0.6, 0.95, 1.2)       # TAP_LANGUAGE's short/middle/long letters and two between
KNOCKS, JITTER, RHYTHMS = 9, 0.05, 20
LEVELS = (0.0, 0.25, 1.0)
EARS = (("mix", 11), ("mix", 29), ("mix", 47))


def record_taps(d, rng, taps, duration):
    """tapear.record's 'quick' physics with an explicit knock list and length (same sensor model, same order of draws
    per knock); kept here so the ear's own file is untouched"""
    p = T.params(d, rng)
    t = np.arange(0, duration, T.GRID)
    world = np.zeros((len(t), 3)); world[:, 2] = 1.0
    base = math.exp(rng.uniform(math.log(p['amp_lo']), math.log(p['amp_hi'])))
    for i, tk in enumerate(taps):
        A = base * (math.exp(rng.uniform(math.log(.6), math.log(1.6))) if i else 1)
        s = t - tk; on = s >= 0; s = s[on]
        ring = T.unit(np.array([0, 0, 1.]) + .3 * rng.normal(size=3))
        fr, tr = rng.uniform(25, 60), rng.uniform(.008, .03)
        world[on] += np.outer(A * np.exp(-s / tr) * np.sin(2 * math.pi * fr * s), ring)
        ang = rng.uniform(0, 2 * math.pi); rock = np.array([math.cos(ang), math.sin(ang), 0])
        fk, tkau = rng.uniform(2.5, 6), p['rock_tau'] * math.exp(rng.normal(0, .15))
        world[on] += np.outer(A * p['rock'] * rng.uniform(.5, 1.5) * np.exp(-s / tkau) * np.sin(2 * math.pi * fk * s), rock)
    sensor = world @ T.rotation(rng, p['tilt'])
    tau = p['dt'] / 3; alpha = T.GRID / (tau + T.GRID)
    ker = alpha * (1 - alpha) ** np.arange(int(8 * tau / T.GRID) + 1)
    pad = np.concatenate([np.repeat(sensor[:1], len(ker) - 1, 0), sensor])
    filt = np.stack([np.convolve(pad[:, j], ker, 'valid') for j in range(3)], 1) / ker.sum()
    dt = p['dt']; true_t = np.arange(rng.uniform(0, dt), duration, dt)
    idx = np.minimum((true_t / T.GRID).astype(int), len(t) - 1)
    rows = filt[idx]
    slope = rng.normal(0, p['drift'], 3) / duration
    sway = p['drift'] * rng.uniform(.3, 1) * np.sin(2 * math.pi * rng.uniform(.3, 1) * true_t[:, None] + rng.uniform(0, 6.3, 3))
    rows = rows + slope * true_t[:, None] + sway + rng.normal(0, p['noise'], rows.shape)
    host = true_t + np.abs(rng.normal(0, p['jitter'] * dt, len(true_t)))
    for i in range(1, len(host)):
        host[i] = max(host[i], host[i - 1] + .1 * dt)
    keep = rng.random(len(host)) >= p['drop']; keep[:3] = True
    return {'kind': 'rhythm', 'goal': 'listen', 'd': d, 'params': p, 'taps': list(taps),
            'true_t': true_t[keep], 't': host[keep], 'acc': rows[keep]}


def rhythm(rng, g):
    taps = [1.3]
    for _ in range(KNOCKS - 1):
        taps.append(taps[-1] + g)
    return [tk + rng.normal(0, JITTER) for tk in taps]


def main(out):
    torch.set_num_threads(4)
    prog_vote = V.compiled(P, Q)
    import learn_beat as LB
    prog_last = LB.compiled(P, Q)
    res = dict(tick=TICK, rings=[P, Q], beats=BEATS, knocks=KNOCKS, jitter=JITTER, rhythms=RHYTHMS, rows=[])
    for d in LEVELS:
        rng = np.random.default_rng(5000 + int(100 * d))
        recs, truth = [], []
        for g in BEATS:
            for _ in range(RHYTHMS):
                taps = sorted(rhythm(rng, g))
                recs.append(record_taps(d, rng, taps, taps[-1] + 1.2))
                truth.append(g)
        for arm, seed in EARS:
            ck = torch.load(ROOT / f'sphero/results/tapear/long/{arm}_s{seed}.pt')
            ear = T.Ear(); ear.load_state_dict(ck['state']); ear.eval()
            pulses = []
            with torch.no_grad():
                for i in range(0, len(recs), 25):
                    pulses += T.ear_pulses(ear, recs[i:i + 25], 16, np.random.default_rng(716))
            for g in BEATS:
                want = round(g / TICK)
                row = dict(d=d, arm=arm, seed=seed, beat_s=g, want_ticks=want, n=0, knocks_heard=[],
                           last=0, last_pm1=0, vote=0, vote_pm1=0, raw_gap_right=0, silent=0)
                for (gg, pl) in zip(truth, pulses):
                    if gg != g:
                        continue
                    row["n"] += 1
                    row["knocks_heard"].append(len(pl))
                    gaps = [max(1, round((b - a) / TICK)) for a, b in zip(pl, pl[1:])]
                    if not gaps:
                        row["silent"] += 1
                        continue
                    row["raw_gap_right"] += sum(x == want for x in gaps) / len(gaps)
                    lv, _ = LB_learned(LB, prog_last, gaps)
                    vv, _ = V.learned(prog_vote, P, Q, gaps)
                    row["last"] += lv == want; row["last_pm1"] += lv is not None and abs(lv - want) <= 1
                    row["vote"] += vv == want; row["vote_pm1"] += vv is not None and abs(vv - want) <= 1
                row["raw_gap_right"] = round(row["raw_gap_right"] / max(1, row["n"] - row["silent"]), 3)
                row["knocks_heard"] = dict(zip(*np.unique(row["knocks_heard"], return_counts=True))) if row["knocks_heard"] else {}
                row["knocks_heard"] = {int(k): int(v) for k, v in row["knocks_heard"].items()}
                res["rows"].append(row)
                print({k: row[k] for k in ("d", "seed", "beat_s", "n", "silent", "raw_gap_right", "last", "last_pm1", "vote", "vote_pm1")},
                      flush=True)
    Path(out).write_text(json.dumps(res, indent=1) + "\n")


def LB_learned(LB, prog, gaps):
    """learn_beat's circuit fed the same tap stream; beat = gap between its flashes after the last tap"""
    taps = [0]
    for g in gaps:
        taps.append(taps[-1] + g)
    L = taps[-1] + 3 * P * Q + 1
    f, bad = LB.run(prog, P, Q, set(taps), L)
    after = [t for t in f if t >= taps[-1]]
    beats = sorted({b - a for a, b in zip(after, after[1:])})
    return (beats[0] if len(beats) == 1 else None), bad


if __name__ == "__main__":
    main(sys.argv[1])
