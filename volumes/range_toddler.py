"""Range check test on the toddler support adders (log 2026-12-13 09:17).

Replays the compiled shelf adders (density-1 strip exports, volumes.ranges.FastStrip) on the toddler's
recorded exact-sum traffic (energy/results/toddler_traffic.npz from JOB=record python energy/toddler_scale.py)
at several input scales, and measures each adder's competence envelope on its school generator.
    python -m volumes.range_toddler         -> volumes/results/range_toddler.json
    python -m volumes.range_toddler draws   -> volumes/results/range_toddler_draws.json: the same sweep on the
        live code path (log 2026-12-13 09:44): densities 0.5-3, DRAWS placement draws each, float32, set
        against live recovery per gains x adder x density (energy/results/toddler_live_g*_a*_S*.json)
"""
import json
import sys
from pathlib import Path

import numpy as np

from . import strip
from .ranges import FastStrip

ROOT = Path(__file__).resolve().parents[1]
SCALES = [0.25, 0.5, 1, 2, 4]


def adder(j):
    return FastStrip(strip.load(dict(kernel="strip", id=f"fsum_L1H3_s{j}", density=1)))


def cancel_mask(a, b):
    s = a + b
    return (np.abs(a) > 0.1) & (np.abs(s) < 0.25 * (np.abs(a) + np.abs(b)))   # energy/toddler_scale.py replay


def replay(f, a, b, ep, S):
    """per tick error of out(t+1)/S vs a(t)+b(t), episodes reset; a, b [T, law, 2]"""
    errs, i0 = [], 0
    for n in ep:
        X = np.stack([a[i0:i0+n], b[i0:i0+n]], 2).transpose(1, 0, 2, 3) * S    # [law, n, 2 inputs, 2]
        o = f.run(X) / S                                                     # [law, n, 2]
        errs.append((o[:, 1:] - (a[i0:i0+n-1] + b[i0:i0+n-1]).transpose(1, 0, 2)).transpose(1, 0, 2))
        i0 += n
    return np.concatenate(errs)                                              # [T', law, 2]


def envelope(f, k, rng, cancel):
    sys.path.insert(0, str(ROOT/"fly"))
    import sumcell
    a = sumcell.arrows_seq(64, 120, rng).numpy().astype(float)
    b = (-a + sumcell.arrows_seq(64, 120, rng, amax=0.06).numpy()) if cancel else sumcell.arrows_seq(64, 120, rng).numpy()
    X = np.stack([a, b], 2) * k
    o = f.run(X) / k
    e = o[:, 11:] - (a + b)[:, 10:-1]
    return float(np.sqrt((e**2).sum(-1).mean())), float(np.sqrt((e**2).sum(-1).mean()) * k)


def main():
    T = np.load(ROOT/"energy"/"results"/"toddler_traffic.npz")
    sys.path.insert(0, str(ROOT/"fly"))
    import sumcell
    g = np.random.default_rng(7)
    a0, b0 = sumcell.arrows_seq(256, 400, g).numpy(), sumcell.arrows_seq(256, 400, g).numpy()
    school_big = float(np.median(np.maximum(np.hypot(*a0.transpose(2, 0, 1)), np.hypot(*b0.transpose(2, 0, 1)))))
    out = dict(school_median_larger=round(school_big, 4), rows=[], envelope=[])
    adders = {j: adder(j) for j in (1, 2, 3)}
    for j, f in adders.items():
        for k in (0.05, 0.1, 0.25, 0.5, 1, 2, 4):
            plain, plain_abs = envelope(f, k, np.random.default_rng(100), False)
            canc, canc_abs = envelope(f, k, np.random.default_rng(100), True)
            out["envelope"].append(dict(adder=j, k=k, rmse=round(plain, 5), rmse_cancel=round(canc, 5),
                                        abs_rmse=round(plain_abs, 5), abs_rmse_cancel=round(canc_abs, 5)))
            print("env", out["envelope"][-1], flush=True)
    for k in (1, 2, 3):
        a, b, ep = T[f"a{k}"], T[f"b{k}"], T[f"ep{k}"]
        big = np.maximum(np.hypot(a[..., 0], a[..., 1]), np.hypot(b[..., 0], b[..., 1]))   # [t, law]
        cm = np.concatenate([cancel_mask(a[i0:i0+n-1], b[i0:i0+n-1]) for i0, n in zip(np.cumsum([0]+list(ep[:-1])), ep)])
        for j, f in adders.items():
            for S in SCALES:
                e = replay(f, a, b, ep, S)
                row = dict(gains=k, adder=j, scale=S, median_larger=[round(float(x), 4) for x in np.median(big, 0) * S],
                           ratio=[round(float(x), 3) for x in np.median(big, 0) * S / school_big],
                           rmse=round(float(np.sqrt((e**2).mean())), 5),
                           rmse_law=[round(float(np.sqrt((e[:, i]**2).mean())), 5) for i in (0, 1)],
                           rmse_cancel=round(float(np.sqrt((e[cm]**2).mean())), 5))
                out["rows"].append(row)
                print(json.dumps(row), flush=True)
    path = Path(__file__).resolve().parent/"results"/"range_toddler.json"
    path.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print("wrote", path)


MS = (0.5, 1, 2, 3)
DRAWS = 8
DSCALES = (0.25, 0.5, 1, 2)


def draws():
    """Sweep per (adder, density, draw) on traffic gains 1-3, float32; then the live table per density."""
    import os
    T = np.load(ROOT/"energy"/"results"/"toddler_traffic.npz")
    n_draws = int(os.environ.get("DRAWS", DRAWS))
    out = dict(draws=n_draws, dtype="float32", rows=[], live=[])
    traffic = {}
    for k in (1, 2, 3):
        a, b, ep = T[f"a{k}"], T[f"b{k}"], T[f"ep{k}"]
        cm = np.concatenate([cancel_mask(a[i0:i0+n-1], b[i0:i0+n-1]) for i0, n in zip(np.cumsum([0]+list(ep[:-1])), ep)])
        traffic[k] = (a, b, ep, cm)
    for j in (1, 2, 3):
        for m in MS:
            for d in range(n_draws):
                f = FastStrip(strip.export(f"fsum_L1H3_s{j}", m, draw=d)[0], np.float32)
                for k, (a, b, ep, cm) in traffic.items():
                    for S in DSCALES:
                        e = replay(f, a, b, ep, S).astype(float)
                        row = dict(gains=k, adder=j, m=m, draw=d, scale=S,
                                   rmse=round(float(np.sqrt((e**2).mean())), 5),
                                   rmse_cancel=round(float(np.sqrt((e[cm]**2).mean())), 5))
                        out["rows"].append(row)
                print(j, m, d, [r["rmse"] for r in out["rows"][-len(DSCALES)*3:][:len(DSCALES)]], flush=True)
    for k in (1, 2, 3):
        for j in (1, 2, 3):
            for S in ("0.5", "2"):
                for r in json.loads((ROOT/"energy"/"results"/f"toddler_live_g{k}_a{j}_S{S}.json").read_text()):
                    out["live"].append(dict(gains=k, adder=j, scale=float(S), g=r["g"], m=r["m"],
                                            recovered=r["recovered"], n=r["n"]))
    path = Path(__file__).resolve().parent/"results"/"range_toddler_draws.json"
    path.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print("wrote", path)


if __name__ == "__main__":
    draws() if sys.argv[1:] == ["draws"] else main()
