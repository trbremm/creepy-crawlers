"""Scout (development pairs only), results/scout_*.json:
  base   how well bare GPT-2 keeps a beat
  value  an oracle 'now' bit times the shared direction, by layer and scale
  index  an oracle look-back (the lag is the period), by layers and strength
"""
import json, os, random, sys
import numpy as np, torch
from core import *

torch.set_num_threads(4)
tok, model = load()
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
WHAT = sys.argv[1] if len(sys.argv) > 1 else "base"
PAIRS = DEV


def run(d, pairs, seed, add=None, look=None, cycles=6):
    """Mean scores over pairs for one period. add/look: functions of (accents) -> dict."""
    rng = random.Random(seed * 1000 + d)
    acc = stream(d, length_for(d, cycles), rng.randrange(d))
    ids = torch.tensor([tokens(acc, ids_of(tok, p)) for p in pairs])
    with torch.no_grad():
        lg = model.forward(ids, add=add(acc) if add else None, look=look(acc) if look else None)
    s0 = start_after_second_accent(acc)
    rows = [score(lg[i], ids[i].tolist(), acc, ids_of(tok, p), s0) for i, p in enumerate(pairs)]
    return {k: float(np.nanmean([r[k] for r in rows])) for k in rows[0]}


def show(tag, rs):
    print(tag + " " + " ".join("d%d: %.2f/%.3f/%.2f" % (d, r["acc_bits"], r["base_bits"], r["cycles"]) for d, r in rs.items()), flush=True)


if WHAT == "base":
    out = {}
    for d in [2, 3, 4, 5, 6, 8, 12, 16, 24, 40, 64, 97]:
        out[d] = run(d, DEV + TEST, 1)
    show("bare (accent bits / base bits / cycles exact)", out)
    json.dump(out, open(OUT + "/scout_base.json", "w"), indent=1)

if WHAT == "value":
    out = []
    for L in range(13):
        v = direction(model, tok, CALIB, L, rng=random.Random(2))
        for scale in [1, 4, 16, 64]:
            rs = {d: run(d, PAIRS, 1, add=lambda acc: {L: value_add(torch.tensor([oracle(acc)], dtype=torch.float32), v, scale)}) for d in [4, 8, 16, 40]}
            show("L%2d x%-2d |v|=%.1f" % (L, scale, v.norm()), rs)
            out.append(dict(layer=L, scale=scale, norm=float(v.norm()), by_d=rs))
    json.dump(out, open(OUT + "/scout_value.json", "w"), indent=1)

if WHAT == "index":
    out = []
    sets = {"all": range(12), "0-3": range(0, 4), "4-7": range(4, 8), "8-11": range(8, 12)}
    sets.update({"L%d" % l: [l] for l in range(12)})
    for name, layers in sets.items():
        for beta in [2, 5, 10, 30]:
            for gated in [0, 1]:
                def look(acc, layers=layers, beta=beta, gated=gated):
                    d = next(i for i, a in enumerate(acc) if a) - next(i for i, a in enumerate(acc[::-1]) if a)  # unused
                    hits = [t for t, a in enumerate(acc) if a]
                    lag = hits[1] - hits[0]
                    m = look_back([lag] * len(acc), len(acc), beta, oracle(acc) if gated else None)
                    return {l: m[None] for l in layers}
                rs = {d: run(d, PAIRS, 1, look=look) for d in [4, 8, 16, 40]}
                show("%-5s beta %-2d %s" % (name, beta, "now-only" if gated else "always  "), rs)
                out.append(dict(layers=name, beta=beta, gated=gated, by_d=rs))
    json.dump(out, open(OUT + "/scout_index.json", "w"), indent=1)

if WHAT == "index2":   # finer choice of layers and strength, development pairs, always-on look-back
    out = []
    sets = {"8-11": range(8, 12), "9-11": range(9, 12), "9-10": [9, 10], "7-11": range(7, 12), "6-11": range(6, 12), "8-10": range(8, 11)}
    for name, layers in sets.items():
        for beta in [6, 8, 10, 14, 20]:
            def look(acc, layers=layers, beta=beta):
                hits = [t for t, a in enumerate(acc) if a]
                lags = [None if t < hits[1] else hits[1] - hits[0] for t in range(len(acc))]
                m = look_back(lags, len(acc), beta)
                return {l: m[None] for l in layers}
            rs = {d: run(d, PAIRS, 3, look=look) for d in [3, 4, 8, 16, 40, 97]}
            show("%-5s beta %-2d" % (name, beta), rs)
            out.append(dict(layers=name, beta=beta, by_d=rs,
                            mean_acc_bits=float(np.mean([r["acc_bits"] for r in rs.values()])),
                            mean_base_bits=float(np.mean([r["base_bits"] for r in rs.values()])),
                            mean_cycles=float(np.mean([r["cycles"] for r in rs.values()]))))
    out.sort(key=lambda r: r["mean_acc_bits"] + r["mean_base_bits"])
    for r in out[:6]:
        print(r["layers"], r["beta"], "bits acc %.3f base %.3f cycles %.3f" % (r["mean_acc_bits"], r["mean_base_bits"], r["mean_cycles"]))
    json.dump(out, open(OUT + "/scout_index2.json", "w"), indent=1)
