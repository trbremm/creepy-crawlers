"""Orientation school: does the orientation of a volume matter for extrapolation?

Task rebuilt from the cognition write-up (extrapolation school): predict a 2D dot 0.5 s ahead.
Usage: python orient.py LOBE SEED [--steps N]
Lobes: cv, ca, relwin, gru, V1 .. V7 (see PREDICTIONS.md). Writes results/<lobe>_s<seed>.json
"""
import json, math, sys, time, argparse, os
import numpy as np
import torch, torch.nn as nn

DT, H, W, NF = 0.05, 10, 8, 10   # step, horizon (steps), window, future cells
NOISE, SCALE = 0.005, 4.0
INIT = float(os.environ.get('RULE_INIT', '0.1'))   # scale of the rule's last layer at start
HERE = os.path.dirname(os.path.abspath(__file__))

# ----------------------------------------------------------------------------- world
def episodes(B, L, rng, mode="mixed", gdir=(0.0, -1.0), g=(0.5, 1.5), shift=0.0, speed=(0.3, 1.0)):
    """Return obs (B,L+H,2) noisy, true (B,L+H,2)."""
    p0 = rng.uniform(-1, 1, (B, 2)) + shift
    ang = rng.uniform(0, 2 * np.pi, B)
    sp = rng.uniform(*speed, B)
    v0 = np.stack([np.cos(ang), np.sin(ang)], 1) * sp[:, None]
    gmag = rng.uniform(*g, B) if isinstance(g, tuple) else np.full(B, float(g))
    if mode == "steady": falls = np.zeros(B, bool)
    elif mode == "falls": falls = np.ones(B, bool)
    else: falls = rng.random(B) < 0.5
    gd = np.array(gdir, float); gd = gd / np.linalg.norm(gd)
    a = (gmag * falls)[:, None] * gd[None]
    t = np.arange(L + H) * DT
    true = p0[:, None] + v0[:, None] * t[None, :, None] + 0.5 * a[:, None] * t[None, :, None] ** 2
    obs = true + rng.normal(0, NOISE, true.shape)
    return obs.astype(np.float32), true.astype(np.float32)

def windows(obs, true, L):
    """All windows t=W-1..L-1. Returns rel (N,W,2) [lag 0 = newest last], newest (N,2), target_true (N,2)."""
    rel, newest, tgt = [], [], []
    for t in range(W - 1, L):
        win = obs[:, t - W + 1:t + 1]
        rel.append(win - obs[:, t:t + 1]); newest.append(obs[:, t]); tgt.append(true[:, t + H])
    return np.concatenate(rel), np.concatenate(newest), np.concatenate(tgt)

EXAMS = {
    "steady": dict(mode="steady"),
    "falls": dict(mode="falls"),
    "shift3": dict(shift=3.0),
    "g2.5": dict(mode="falls", g=2.5),
    "speed2": dict(speed=(0.6, 2.0)),
    "steps80": dict(L=80),
    "side": dict(mode="falls", gdir=(1.0, 0.0)),
    "diag": dict(mode="falls", gdir=(1.0, -1.0)),
    "up": dict(mode="falls", gdir=(0.0, 1.0)),
}

# ----------------------------------------------------------------------------- rules
def polyfit_pred(rel, deg):
    ts = (np.arange(W) - (W - 1)) * DT          # oldest .. newest(0)
    X = np.stack([ts ** k for k in range(deg + 1)], 1)
    P = np.linalg.pinv(X)                       # (deg+1, W)
    coef = np.einsum("kw,nwd->nkd", P, rel)
    tf = H * DT
    return sum(coef[:, k] * tf ** k for k in range(deg + 1))   # displacement from the newest observed frame

# ----------------------------------------------------------------------------- volumes
def geometry(kind, rng):
    """Return dict: N cells, axes list of (minus,plus) index arrays (N = pad), input cell ids (W, oldest->newest), readout id."""
    T = W + NF
    if kind in ("line", "line54"):
        extra = 0 if kind == "line" else (54 - T) // 2
        N = T + 2 * extra
        idx = np.arange(N)
        minus = np.where(idx > 0, idx - 1, N); plus = np.where(idx < N - 1, idx + 1, N)
        inp = extra + np.arange(W); out = extra + T - 1
        return dict(N=N, axes=[(minus, plus)], inp=inp, out=out)
    if kind in ("sheet", "sheet_shuf"):
        O = 3; N = T * O
        cid = lambda t, o: t * O + o
        tm = np.full(N, N); tp = np.full(N, N); om = np.full(N, N); op = np.full(N, N)
        for t in range(T):
            for o in range(O):
                c = cid(t, o)
                if t > 0: tm[c] = cid(t - 1, o)
                if t < T - 1: tp[c] = cid(t + 1, o)
                if o > 0: om[c] = cid(t, o - 1)
                if o < O - 1: op[c] = cid(t, o + 1)
        axes = [(tm, tp), (om, op)]
        if kind == "sheet_shuf":   # rewire every slot at random: same cells, same slot degree counts, no geometry
            axes = [tuple(rng.permutation(a) for a in ax) for ax in axes]
        return dict(N=N, axes=axes, inp=np.array([cid(t, 0) for t in range(W)]), out=cid(T - 1, 0))
    raise ValueError(kind)

class Rule(nn.Module):
    def __init__(self, C, d_in, n_axes, hid=48):
        super().__init__()
        self.f = nn.Sequential(nn.Linear(C + d_in + 1 + 2 * n_axes * C, hid), nn.Tanh(), nn.Linear(hid, C))
        with torch.no_grad(): self.f[2].weight.mul_(INIT); self.f[2].bias.zero_()

class Volume(nn.Module):
    """One shared residual local rule over a cell geometry; K canals (1D projections) or joint 2D cells."""
    def __init__(self, geo, canals, tied=True, C=16, R=20):
        super().__init__()
        self.geo, self.C, self.R = geo, C, R
        self.joint = canals is None
        d = 2 if self.joint else 1
        if not self.joint:
            U = torch.tensor([[math.cos(math.radians(a)), math.sin(math.radians(a))] for a in canals], dtype=torch.float32)
            self.register_buffer("U", U); self.register_buffer("Upinv", torch.linalg.pinv(U))
        K = 1 if self.joint else len(canals)
        self.K = K
        n_rules = 1 if (tied or self.joint) else K
        self.rules = nn.ModuleList(Rule(C, d, len(geo["axes"])) for _ in range(n_rules))
        self.heads = nn.ModuleList(nn.Linear(C, d) for _ in range(n_rules))
        N = geo["N"]
        x_flag = torch.zeros(N + 1, 1); x_flag[torch.tensor(geo["inp"])] = 1
        self.register_buffer("flag", x_flag)
        live = torch.ones(N + 1, 1); live[N] = 0; self.register_buffer("live", live)   # pad cell stays empty
        self.register_buffer("inp", torch.tensor(geo["inp"]))
        pad = np.array([N])
        self.nbr = [torch.tensor(np.concatenate([ax[j], pad])) for ax in geo["axes"] for j in (0, 1)]

    def run(self, x, rule, head):   # x (B, W, d) scaled, oldest->newest
        B, _, d = x.shape; N = self.geo["N"]
        xin = torch.zeros(B, N + 1, d); xin[:, self.inp] = x
        flag = self.flag.expand(B, -1, -1)
        h = torch.zeros(B, N + 1, self.C)
        for _ in range(self.R):
            parts = [h, xin, flag]
            parts += [h[:, nb] for nb in self.nbr]
            dh = rule.f(torch.cat(parts, -1))
            h = h + dh * self.live
        return head(h[:, self.geo["out"]])

    def forward(self, rel):   # rel (B, W, 2) scaled -> (B, 2) scaled displacement
        if self.joint: return self.run(rel, self.rules[0], self.heads[0])
        proj = torch.einsum("bwd,kd->kbw", rel, self.U)        # (K, B, W)
        if len(self.rules) == 1:
            y = self.run(proj.reshape(-1, W, 1), self.rules[0], self.heads[0]).reshape(self.K, -1)
        else:
            y = torch.stack([self.run(proj[k][..., None], self.rules[k], self.heads[k])[:, 0] for k in range(self.K)])
        return torch.einsum("dk,kb->bd", self.Upinv, y)

class RelWin(nn.Module):
    def __init__(self):
        super().__init__(); self.f = nn.Sequential(nn.Linear(2 * W, 64), nn.Tanh(), nn.Linear(64, 64), nn.Tanh(), nn.Linear(64, 2))
    def forward(self, rel): return self.f(rel.reshape(len(rel), -1))

class GRUAbs(nn.Module):
    def __init__(self):
        super().__init__(); self.g = nn.GRU(2, 24, batch_first=True); self.o = nn.Linear(24, 2)
    def forward(self, obs): return self.o(self.g(obs)[0])   # (B,L,2) -> displacement at each step

def build(lobe, rng):
    if lobe == "relwin": return RelWin()
    if lobe == "gru": return GRUAbs()
    return {
        "V1": lambda: Volume(geometry("line", rng), None),
        "V2": lambda: Volume(geometry("line", rng), [0, 90]),
        "V3": lambda: Volume(geometry("line", rng), [0, 45, 90, 135]),
        "V4": lambda: Volume(geometry("sheet", rng), [0, 90]),
        "V5": lambda: Volume(geometry("line54", rng), [0, 90]),
        "V6": lambda: Volume(geometry("sheet_shuf", rng), [0, 90]),
        "V7": lambda: Volume(geometry("line", rng), [0, 90], tied=False),
        # added after seed 0 (post-hoc, see PREDICTIONS.md): push-pull canal pairs, like the two ears
        "V8": lambda: Volume(geometry("line", rng), [0, 90, 180, 270]),
        "V9": lambda: Volume(geometry("sheet", rng), [0, 90, 180, 270]),
    }[lobe]()

# ----------------------------------------------------------------------------- train / eval
def evaluate(lobe, model, seed, n=100):
    out = {}
    for name, cfg in EXAMS.items():
        cfg = dict(cfg); L = cfg.pop("L", 40)
        rng = np.random.default_rng(10_000 + seed * 100 + list(EXAMS).index(name))
        obs, true = episodes(n, L, rng, **cfg)
        rel, newest, tgt = windows(obs, true, L)
        if lobe in ("cv", "ca"):
            disp = polyfit_pred(rel, 1 if lobe == "cv" else 2)
        elif lobe == "gru":
            with torch.no_grad(): d = model(torch.tensor(obs[:, :L])).numpy()
            disp = np.concatenate([d[:, t] for t in range(W - 1, L)])
        else:
            r = torch.tensor(rel) * SCALE
            with torch.no_grad(): disp = model(r).numpy() / SCALE
        out[name] = float(np.linalg.norm(newest + disp - tgt, axis=1).mean())
        if lobe == "V4" and name in ("steady", "falls"):   # leak check: shuffle frames in time
            perm = np.stack([rng.permutation(W) for _ in range(len(rel))])
            rs = np.take_along_axis(rel, perm[..., None], 1)
            with torch.no_grad(): d2 = model(torch.tensor(rs) * SCALE).numpy() / SCALE
            out[name + "_shuffled"] = float(np.linalg.norm(newest + d2 - tgt, axis=1).mean())
    return out

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("lobe"); ap.add_argument("seed", type=int)
    ap.add_argument("--steps", type=int, default=1500); ap.add_argument("--batch", type=int, default=128); ap.add_argument("--lr", type=float, default=3e-3); ap.add_argument("--tag", default="")
    a = ap.parse_args()
    torch.set_num_threads(1); torch.manual_seed(a.seed); rng = np.random.default_rng(a.seed)
    t0 = time.time(); model = None; curve = []
    if a.lobe not in ("cv", "ca"):
        model = build(a.lobe, rng)
        opt = torch.optim.Adam(model.parameters(), a.lr)
        sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, a.steps)
        for step in range(a.steps):
            if a.lobe == "gru":
                obs, true = episodes(32, 40, rng)
                pred = model(torch.tensor(obs[:, :40]))[:, W - 1:]
                tgt = torch.tensor(true[:, W - 1 + H:40 + H] - obs[:, W - 1:40])
                loss = ((pred - tgt) ** 2).mean() * SCALE ** 2
            else:
                obs, true = episodes(a.batch // 8 + 1, 40, rng)
                rel, newest, tgt = windows(obs, true, 40)
                pick = rng.choice(len(rel), a.batch, replace=False)
                pred = model(torch.tensor(rel[pick]) * SCALE)
                loss = ((pred - torch.tensor(tgt[pick] - newest[pick]) * SCALE) ** 2).mean()
            opt.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_(model.parameters(), 1.0); opt.step(); sched.step()
            if step % 100 == 0 or step == a.steps - 1:
                loss = loss.item(); curve.append((step, loss)); print(a.lobe, a.seed, step, f"{loss:.5f}", flush=True)
        model.eval()
    res = dict(init=INIT, lr=a.lr, lobe=a.lobe, seed=a.seed, steps=a.steps, params=sum(p.numel() for p in model.parameters()) if model else 0,
               secs=round(time.time() - t0), curve=curve, err=evaluate(a.lobe, model, a.seed))
    if model is not None and os.environ.get('SAVE'): torch.save(model.state_dict(), os.path.join(HERE, 'results', f'{a.lobe}{a.tag}_s{a.seed}.pt'))
    json.dump(res, open(os.path.join(HERE, "results", f"{a.lobe}{a.tag}_s{a.seed}.json"), "w"), indent=1)
    print(json.dumps(res["err"]))

if __name__ == "__main__":
    main()
