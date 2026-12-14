"""The beat graft on fresh word pairs: every arm on the same streams.

  python graft/beat.py            -> results/beat.json  (teacher-forced, TEST pairs)
Env: PERIODS, SEEDS (phase seeds), ARMS, TAG, PAIRS=test|dev, LAYERS (8-11), BETA (10).
Layers and strength were chosen on the development pairs (scout.py index2).
"""
import json, os, random, sys, time
import numpy as np, torch
from core import *

torch.set_num_threads(int(os.environ.get("THREADS", "4")))
HERE = os.path.dirname(os.path.abspath(__file__))
PERIODS = [int(x) for x in os.environ.get("PERIODS", "2,3,4,5,6,7,8,10,12,16,20,24,32,40,50,64,81,97").split(",")]
SEEDS = [int(x) for x in os.environ.get("SEEDS", "1,2,3").split(",")]
lo, hi = os.environ.get("LAYERS", "8-11").split("-")
LAYERS = range(int(lo), int(hi) + 1)
BETA = float(os.environ.get("BETA", "10"))
P, Q = 9, 11                                 # the genome's two rings: 20 cells, periods up to 99
PAIRS = TEST if os.environ.get("PAIRS", "test") == "test" else DEV
TAG = os.environ.get("TAG", "")
VALUE = json.loads(os.environ.get("VALUE", '{"layer": 10, "scale": 64}'))   # value port, chosen on dev
TOKEN_SCALE = float(os.environ.get("TOKEN_SCALE", "40"))

tok, model = load()
WU = model.w["wte.weight"]
_dir = {}


def shared_dir(layer):
    if layer not in _dir:
        _dir[layer] = direction(model, tok, CALIB, layer, rng=random.Random(2))
    return _dir[layer]


def look_all(lags, T, beta):
    """Every earlier place at a whole number of periods back (a mean over all matches)."""
    m = torch.zeros(T, T)
    for t, lag in enumerate(lags):
        if lag:
            for s in range(t + 1 - lag, -1, -lag):
                m[t, s] = beta
    return m


def layers_of(m):
    return {l: m[None] for l in LAYERS}


def arm(name, acc, pids, rng):
    """-> (add, look) for one stream; pids (B, 2) token ids of the batch's pairs."""
    T = len(acc)
    f = lambda xs: torch.tensor([xs], dtype=torch.float32)
    if name == "bare":
        return None, None
    if name == "value_shared_oracle":        # one shared direction, perfect timing
        L = VALUE["layer"]
        return {L: value_add(f(oracle(acc)), shared_dir(L), VALUE["scale"])}, None
    if name == "value_token_rings":          # ceiling: the port is told which word (L36: a leak by design)
        now, _ = run_organ(Rings(P, Q), acc)
        v = WU[pids[:, 1]] - WU[pids[:, 0]]
        v = v / v.norm(dim=-1, keepdim=True) * TOKEN_SCALE
        return {12: f(now)[0][None, :, None] * v[:, None, :]}, None
    organs = {"index_rings": lambda: Rings(P, Q), "index_counter": lambda: Counter(P * Q + 2),
              "index_rings_now": lambda: Rings(P, Q), "index_rings_all": lambda: Rings(P, Q),
              "index_small_rings": lambda: Rings(4, 5),
              "index_scrambled": lambda: Rings(P, Q, scramble=(SCR[0], SCR[1]))}
    if name == "index_oracle":
        hits = [t for t, a in enumerate(acc) if a]
        lags = [None if t < hits[1] else hits[1] - hits[0] for t in range(T)]
        return None, layers_of(look_back(lags, T, BETA))
    if name == "index_wrong_lag":            # right kind of signal, wrong number
        hits = [t for t, a in enumerate(acc) if a]
        d = hits[1] - hits[0]
        w = rng.choice([x for x in range(2, 100) if x % d])
        return None, layers_of(look_back([None if t < hits[1] else w for t in range(T)], T, BETA))
    if name == "index_random_place":         # look somewhere, anywhere earlier
        hits = [t for t, a in enumerate(acc) if a]
        m = torch.zeros(T, T)
        for t in range(hits[1], T):
            m[t, rng.randrange(t + 1)] = BETA
        return None, layers_of(m)
    now, lags = run_organ(organs[name](), acc)
    if name == "index_rings_now":
        return None, layers_of(look_back(lags, T, BETA, now))
    if name == "index_rings_all":
        return None, layers_of(look_all(lags, T, BETA))
    return None, layers_of(look_back(lags, T, BETA))


_r = random.Random(7)
SCR = [_r.sample(range(P), P), _r.sample(range(Q), Q)]
ARMS = os.environ.get("ARMS", "bare,value_shared_oracle,value_token_rings,index_oracle,index_rings,index_counter,"
                      "index_small_rings,index_rings_now,index_rings_all,index_scrambled,index_wrong_lag,index_random_place").split(",")


def main():
    pids = torch.tensor([ids_of(tok, p) for p in PAIRS])
    rows, t0 = [], time.time()
    for d in PERIODS:
        for seed in SEEDS:
            rng = random.Random(seed * 1000 + d)
            acc = stream(d, length_for(d, 5), rng.randrange(max(1, d - 1)))
            ids = torch.tensor([tokens(acc, tuple(p)) for p in pids.tolist()])
            s0 = start_after_second_accent(acc)
            for name in ARMS:
                add, look = arm(name, acc, pids, random.Random(seed * 77 + d))
                with torch.no_grad():
                    lg = model.forward(ids, add=add, look=look)
                for i, p in enumerate(PAIRS):
                    r = score(lg[i], ids[i].tolist(), acc, tuple(pids[i].tolist()), s0)
                    rows.append(dict(arm=name, d=d, seed=seed, pair="/".join(p), **r))
        print("d", d, "%.0fs" % (time.time() - t0), flush=True)
    summary = {}
    for name in ARMS:
        summary[name] = {}
        for d in PERIODS:
            rs = [r for r in rows if r["arm"] == name and r["d"] == d]
            summary[name][d] = {k: float(np.nanmean([r[k] for r in rs])) for k in ("acc_bits", "base_bits", "cycles", "acc_top", "base_top")}
            summary[name][d]["n"] = len(rs)
        tot = [r for r in rows if r["arm"] == name]
        print("%-22s cycles exact %.3f  accent bits %.2f  base bits %.3f  (n=%d streams)" % (
            name, np.nanmean([r["cycles"] for r in tot]), np.nanmean([r["acc_bits"] for r in tot]),
            np.nanmean([r["base_bits"] for r in tot]), len(tot)), flush=True)
    json.dump(dict(periods=PERIODS, seeds=SEEDS, pairs=PAIRS, layers=list(LAYERS), beta=BETA, rings=[P, Q],
                   value=VALUE, token_scale=TOKEN_SCALE, summary=summary, rows=rows),
              open(os.path.join(HERE, "results", "beat%s.json" % TAG), "w"))


if __name__ == "__main__":
    main()
