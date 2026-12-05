"""Feelings school: feelings as the operators that decide what to practise, when to break a school down, and which lobe to trust.

Design and predictions: PREDICTIONS.md (written before any run). World and lobes: ../cog_orient/orient.py (dot world, predict 0.5 s ahead).
Usage: python feel.py COND SEED [--steps 3000]
COND: feel | rr (no feelings, round robin) | shuf (shuffled feelings) | rawcur (curiosity = plain error)
Writes results/<cond>_s<seed>.json
"""
import os, sys, json, time, argparse, math
os.environ.setdefault("RULE_INIT", "1.0")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "cog_orient"))
import numpy as np
import torch, torch.nn as nn
import orient as O
from orient import W, H, DT, NOISE, SCALE

SCHOOLS = ["A_steady", "B_falls", "C_anydir", "D_strong", "E_noiseTV", "F_steadycopy"]
EASIER = {"A_steady": None, "B_falls": "A_steady", "C_anydir": "B_falls", "D_strong": "B_falls",
          "E_noiseTV": None, "F_steadycopy": None}
LOBES = ["V8", "relwin"]
BLOCK, PROBE_EVERY = 100, 25
RECORD = os.environ.get("RECORD", "0") == "1"   # added after the seed-0 pilot, see PREDICTIONS.md

# ----------------------------------------------------------------------------- world: one generator for every school
def flights(B, L, rng, falls, gmag, gdir, shift=0.0, speed=(0.3, 1.0), switch=None):
    """Per-flight gravity. falls (B,) bool, gmag (B,), gdir (B,2) unit. switch: (t_switch, falls2, gmag2, gdir2) changes gravity mid-flight."""
    p0 = rng.uniform(-1, 1, (B, 2)) + shift
    ang = rng.uniform(0, 2 * np.pi, B); sp = rng.uniform(*speed, B)
    v = np.stack([np.cos(ang), np.sin(ang)], 1) * sp[:, None]
    a = (gmag * falls)[:, None] * gdir
    if switch is not None:
        ts, f2, g2, d2 = switch; a2 = (g2 * f2)[:, None] * d2
    true = np.zeros((B, L + H, 2)); p = p0.copy()
    for t in range(L + H):   # exact constant-acceleration steps
        acc = a2 if (switch is not None and t >= ts) else a
        true[:, t] = p; p = p + v * DT + 0.5 * acc * DT ** 2; v = v + acc * DT
    obs = true + rng.normal(0, NOISE, true.shape)
    return obs.astype(np.float32), true.astype(np.float32)

def rand_dirs(B, rng):
    t = rng.uniform(0, 2 * np.pi, B); return np.stack([np.cos(t), np.sin(t)], 1)

def school_batch(school, n, rng):
    """Returns rel (n,W,2), newest (n,2), target displacement (n,2)."""
    nE = n // 8 + 1; L = 40
    down = np.tile([0.0, -1.0], (nE, 1)); ones = np.ones(nE, bool)
    if school in ("A_steady", "F_steadycopy", "E_noiseTV"): cfg = (~ones, np.zeros(nE), down)
    elif school == "B_falls": cfg = (ones, rng.uniform(0.5, 1.5, nE), down)
    elif school == "C_anydir": cfg = (ones, rng.uniform(0.5, 1.5, nE), rand_dirs(nE, rng))
    elif school == "D_strong": cfg = (ones, rng.uniform(2.0, 3.0, nE), down)
    obs, true = flights(nE, L, rng, *cfg)
    rel, newest, tgt = O.windows(obs, true, L)
    pick = rng.choice(len(rel), n, replace=False)
    rel, newest, d = rel[pick], newest[pick], tgt[pick] - newest[pick]
    if school == "E_noiseTV":   # target is random: nothing to learn
        r = 0.6 * np.sqrt(rng.uniform(0, 1, n)); th = rng.uniform(0, 2 * np.pi, n)
        d = np.stack([r * np.cos(th), r * np.sin(th)], 1).astype(np.float32)
    return rel, newest, d

def rel_err(model, rel, d):
    """Relative MSE: 1.0 = no better than predicting no motion."""
    with torch.no_grad(): p = model(torch.tensor(rel) * SCALE).numpy() / SCALE
    return float(((p - d) ** 2).sum(1).mean() / (d ** 2).sum(1).mean())

# ----------------------------------------------------------------------------- the feelings rule (same for every lobe and school)
class Feel:
    def __init__(self, raw=False):
        self.raw = raw
        self.ef = None; self.var = 0.0; self.visits = 0; self.lp = []; self.stuck = 0; self.best = None
    def probe(self, e):   # every probe: fast average and spread (for surprise and comfort)
        if self.ef is None: self.ef = e; return 0.0
        s = max(0.0, (e - self.ef) / math.sqrt(self.var + 1e-4))
        self.var = 0.8 * self.var + 0.2 * (e - self.ef) ** 2
        self.ef = 0.6 * self.ef + 0.4 * e
        return s
    def practised(self, e0, e1):   # after a practised block: learning progress
        self.visits += 1
        if RECORD:   # progress = beating my own best on this school (a drop that only undoes forgetting does not count)
            ref = e0 if self.best is None else min(self.best, e0 if self.visits == 1 else self.best)
            g = (ref - e1) / max(ref, 0.02); self.best = e1 if self.best is None else min(self.best, e1)
        else:
            g = (e0 - e1) / max(e0, 0.02)
        self.lp = (self.lp + [g])[-3:]
        self.stuck = self.stuck + 1 if np.mean(self.lp) < 0.03 else 0
    def values(self):
        e = 1.0 if self.ef is None else min(self.ef, 1.5)
        lp = float(np.mean(self.lp)) if self.lp else 0.0
        stuck = min(1.0, self.stuck / 2)
        cur = e if self.raw else max(0.0, lp) + 0.5 / math.sqrt(1 + self.visits)
        return dict(curiosity=cur, boredom=stuck * float(np.clip(1 - e / 0.1, 0, 1)),
                    frustration=stuck * float(np.clip((e - 0.3) / 0.5, 0, 1)),
                    comfort=math.exp(-e / 0.1), error=e, progress=lp)

def choose(feels, rng, temp=0.25):
    sc = np.array([2 * f["curiosity"] - f["boredom"] - f["frustration"] for f in feels])
    p = np.exp((sc - sc.max()) / temp); p /= p.sum()
    return int(rng.choice(len(p), p=p)), p

# ----------------------------------------------------------------------------- training one lobe under a condition
def train_lobe(lobe, cond, seed, steps, log):
    rng = np.random.default_rng(seed * 10 + LOBES.index(lobe)); torch.manual_seed(seed * 10 + LOBES.index(lobe))
    probe_rng = np.random.default_rng(999)
    probes = {s: school_batch(s, 96, probe_rng) for s in SCHOOLS}
    def fresh():
        m = O.build(lobe, rng); return m, torch.optim.Adam(m.parameters(), 3e-3)
    model, opt = fresh()
    lr_at = lambda st: 3e-3 * 0.5 * (1 + math.cos(math.pi * st / steps))
    feels = {s: Feel(raw=(cond == "rawcur")) for s in SCHOOLS}
    hist = []; restarts = 0; step = 0; b = 0
    while step < steps:
        vals = [feels[s].values() for s in SCHOOLS]
        if cond == "shuf": vals = [vals[i] for i in rng.permutation(len(vals))]
        if cond == "rr": k, p = b % len(SCHOOLS), None
        else: k, p = choose(vals, rng)
        chosen = SCHOOLS[k]; school = chosen; broke = False
        # break down on frustration: practise the easier rung instead
        if cond != "rr":
            while EASIER[school] is not None and vals[SCHOOLS.index(school)]["frustration"] > 0.5:
                school = EASIER[school]; broke = True
        # frustration at the bottom rung: the lobe predicts nothing even on steady motion -> fresh rule
        restarted = False
        if cond != "rr" and step >= 300 and step <= steps // 3 and restarts < 2:
            base = vals[SCHOOLS.index("A_steady")]
            if base["error"] > 0.9 and base["frustration"] > 0.5:
                model, opt = fresh(); restarts += 1; restarted = True
                for s in SCHOOLS: feels[s] = Feel(raw=(cond == "rawcur"))
        e0 = rel_err(model, *probes[school][::2]); surpr = {}
        for i in range(BLOCK):
            for g in opt.param_groups: g["lr"] = lr_at(step)
            rel, newest, d = school_batch(school, 128, rng)
            pred = model(torch.tensor(rel) * SCALE)
            loss = ((pred - torch.tensor(d) * SCALE) ** 2).mean()
            opt.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_(model.parameters(), 1.0); opt.step(); step += 1
            if (i + 1) % PROBE_EVERY == 0:
                for s in SCHOOLS:
                    surpr[s] = max(surpr.get(s, 0), feels[s].probe(rel_err(model, *probes[s][::2])))
            if step >= steps: break
        e1 = rel_err(model, *probes[school][::2]); feels[school].practised(e0, e1)
        rec = dict(block=b, step=step, chosen=chosen, practised=school, broke=broke, restarted=restarted, loss=loss.item(),
                   feel={s: {k2: round(v, 4) for k2, v in feels[s].values().items()} for s in SCHOOLS},
                   surprise={s: round(v, 3) for s, v in surpr.items()}, p=None if p is None else [round(x, 3) for x in p])
        hist.append(rec)
        print(f"{cond} s{seed} {lobe} step {step:5d} chose {chosen:13s} practised {school:13s} loss {float(loss):.4f} "
              + " ".join(f"{s[0]}:e{feels[s].values()['error']:.2f}" for s in SCHOOLS) + (" RESTART" if restarted else ""), file=log, flush=True)
        b += 1
    model.eval()
    return model, hist, restarts

# ----------------------------------------------------------------------------- exams
def exam_static(model, seed, n=100):
    out = {}
    for s in ["A_steady", "B_falls", "C_anydir", "D_strong", "E_noiseTV"]:
        rel, newest, d = school_batch(s, 2000, np.random.default_rng(20_000 + seed * 10 + SCHOOLS.index(s)))
        with torch.no_grad(): p = model(torch.tensor(rel) * SCALE).numpy() / SCALE
        out[s] = float(np.linalg.norm(p - d, axis=1).mean()); out[s + "_rel"] = rel_err(model, rel, d)
    for name in ["side", "up", "diag", "g2.5"]:
        cfg = dict(O.EXAMS[name]); L = cfg.pop("L", 40)
        rng = np.random.default_rng(30_000 + seed * 10 + list(O.EXAMS).index(name))
        obs, true = O.episodes(n, L, rng, **cfg); rel, newest, tgt = O.windows(obs, true, L)
        with torch.no_grad(): p = model(torch.tensor(rel) * SCALE).numpy() / SCALE
        out[name] = float(np.linalg.norm(newest + p - tgt, axis=1).mean())
    return out

def exam_switch(models, seed, n=200, L=60, ts=30):
    """Gravity turns on (half the flights) or changes direction (the other half) at step ts.
    Lobes: CV rule, V8, relwin. Mixes: plain average, comfort+surprise, comfort only (no surprise), shuffled comfort."""
    rng = np.random.default_rng(40_000 + seed)
    on = rng.random(n) < 0.5
    f1 = ~on; g1 = rng.uniform(0.5, 1.5, n); d1 = rand_dirs(n, rng)
    g2 = rng.uniform(0.5, 1.5, n); d2 = rand_dirs(n, rng)
    obs, true = flights(n, L, rng, f1, g1, d1, switch=(ts, np.ones(n, bool), g2, d2))
    preds = {}
    ts_all = list(range(W - 1, L))
    rel = np.stack([obs[:, t - W + 1:t + 1] - obs[:, t:t + 1] for t in ts_all], 1)   # (n,T,W,2)
    newest = obs[:, ts_all]; tgt = true[:, [t + H for t in ts_all]]
    preds["cv"] = np.stack([O.polyfit_pred(rel[:, i], 1) for i in range(len(ts_all))], 1)
    for nm, m in models.items():
        with torch.no_grad():
            preds[nm] = (m(torch.tensor(rel.reshape(-1, W, 2)) * SCALE).numpy() / SCALE).reshape(n, len(ts_all), 2)
    names = list(preds); P = np.stack([preds[k] for k in names], 0)   # (K,n,T,2)
    err = np.linalg.norm(newest[None] + P - tgt[None], axis=-1)        # (K,n,T) per-lobe error, known H steps later
    T = len(ts_all); K = len(names)
    def mix(mode):
        ef = np.full((K, n), 0.1); var = np.full((K, n), 1e-3); out = np.zeros((n, T, 2)); srng = np.random.default_rng(seed)
        for i in range(T):
            if mode == "avg": w = np.ones((K, n))
            else:
                c = ef.copy()
                if mode == "shuf": c = c[srng.permutation(K)]
                w = np.exp(-c / 0.03); w = w / w.sum(0, keepdims=True)
            w = w / w.sum(0, keepdims=True)
            out[:, i] = (w[..., None] * P[:, :, i]).sum(0)
            j = i - H   # the error of the prediction made H steps ago is now known
            if j >= 0:
                e = err[:, :, j]
                if mode in ("feel", "shuf"):
                    surprised = (e - ef) / np.sqrt(var + 1e-4) > 3
                    ef = np.where(surprised, e, ef)   # surprise: drop old trust at once
                var = 0.8 * var + 0.2 * (e - ef) ** 2
                ef = 0.7 * ef + 0.3 * e
        return np.linalg.norm(newest + out - tgt, axis=-1)
    res = {}
    after = np.array(ts_all) >= ts + 5
    for k, nm in enumerate(names): res[nm] = dict(all=float(err[k].mean()), after=float(err[k][:, after].mean()))
    for mode in ["avg", "feel", "comfort", "shuf"]:
        e = mix(mode); res["mix_" + mode] = dict(all=float(e.mean()), after=float(e[:, after].mean()))
    return res

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("cond"); ap.add_argument("seed", type=int)
    ap.add_argument("--steps", type=int, default=3000); ap.add_argument("--tag", default="")
    a = ap.parse_args(); torch.set_num_threads(1)
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True); os.makedirs(os.path.join(HERE, "logs"), exist_ok=True)
    log = open(os.path.join(HERE, "logs", f"{a.cond}{a.tag}_s{a.seed}.log"), "w")
    t0 = time.time(); models = {}; out = dict(cond=a.cond, seed=a.seed, steps=a.steps, lobes={})
    for lobe in LOBES:
        m, hist, restarts = train_lobe(lobe, a.cond, a.seed, a.steps, log)
        models[lobe] = m
        share = {s: sum(r["practised"] == s for r in hist) / len(hist) for s in SCHOOLS}
        late = [r for r in hist if r["step"] > 1000]
        share_late = {s: sum(r["practised"] == s for r in late) / max(1, len(late)) for s in SCHOOLS}
        chosen_late = {s: sum(r["chosen"] == s for r in late) / max(1, len(late)) for s in SCHOOLS}
        out["lobes"][lobe] = dict(restarts=restarts, share=share, share_after1000=share_late, chosen_after1000=chosen_late,
                                  exam=exam_static(m, a.seed), history=hist)
        print(lobe, json.dumps(out["lobes"][lobe]["exam"]), file=log, flush=True)
    out["switch"] = exam_switch(models, a.seed)
    out["secs"] = round(time.time() - t0)
    print(json.dumps(out["switch"]), file=log, flush=True)
    json.dump(out, open(os.path.join(HERE, "results", f"{a.cond}{a.tag}_s{a.seed}.json"), "w"), indent=1)

if __name__ == "__main__":
    main()
