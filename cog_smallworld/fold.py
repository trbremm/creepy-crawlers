"""Learned fold: let the ordered sheet choose which few distant cells touch (cog_smallworld, 2026-12-05).

Inspired by DNA looping / protein folding: the chain stays local and ordered; a few learned contacts bring far
cells together. Same sheet, task and recipe as smallworld.py (V4 sheet + one shortcut slot, 20 settles).

  LF   soft contact map: each cell c gets shortcut input  g_c * sum_s P[c,s] h_s,  P = softmax(logits_c / tau)
       over non-self, non-lattice cells; gate g_c = sigmoid(.). tau anneals 1 -> 0.05 (rows become one-hot),
       and an L1 cost LAM * sum(g) (default 1e-3) makes contacts pay for themselves.
  F2, F9  hard retrain from scratch (new weights, same seed) with the top-2 / top-9 contacts of the trained LF
       (largest gates, source = argmax of the row). Same budget as random S1 (2) and S5 (9) -> learned vs random placement.

Usage: python fold.py LF SEED ; then python fold.py F2 SEED ; python fold.py F9 SEED
"""
import json, os, sys, time, argparse
import numpy as np, torch, torch.nn as nn
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import smallworld as SW
O = SW.O
LAM = float(os.environ.get("LAM", "1e-3"))

class FoldVolume(SW.SWVolume):
    def __init__(self, geo, canals):
        super().__init__(geo, canals)
        N = geo["N"]
        mask = torch.zeros(N, N, dtype=torch.bool)
        for nb in self.nbr[:-1]:
            for c in range(N):
                if nb[c] < N: mask[c, nb[c]] = True
        mask |= torch.eye(N, dtype=torch.bool)
        self.register_buffer("mask", mask)
        self.logits = nn.Parameter(torch.randn(N, N) * 0.01)
        self.gate = nn.Parameter(torch.full((N,), -1.0))
        self.tau = 1.0

    def contact(self):
        P = torch.softmax(self.logits.masked_fill(self.mask, -1e9) / self.tau, -1)
        return torch.sigmoid(self.gate)[:, None] * P            # (N, N): target c reads source s

    def run(self, x, rule, head):
        B, _, d = x.shape; N = self.geo["N"]
        xin = torch.zeros(B, N + 1, d); xin[:, self.inp] = x
        flag = self.flag.expand(B, -1, -1); h = torch.zeros(B, N + 1, self.C)
        A = self.contact()
        for _ in range(self.R):
            sc = torch.cat([torch.einsum("cs,bsk->bck", A, h[:, :N]), torch.zeros(B, 1, self.C)], 1)
            parts = [h, xin, flag] + [h[:, nb] for nb in self.nbr[:-1]] + [sc]
            h = h + rule.f(torch.cat(parts, -1)) * self.live
        return head(h[:, self.geo["out"]])

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("lobe"); ap.add_argument("seed", type=int)
    ap.add_argument("--steps", type=int, default=3000); ap.add_argument("--batch", type=int, default=128); ap.add_argument("--lr", type=float, default=3e-3)
    a = ap.parse_args()
    torch.set_num_threads(1); torch.manual_seed(a.seed); rng = np.random.default_rng(a.seed)
    geo = SW.geometry("S0", rng)          # ordered sheet, empty shortcut slot
    if a.lobe == "LF":
        model = FoldVolume(geo, [0, 90])
    else:
        k = int(a.lobe[1:]); lf = json.load(open(os.path.join(HERE, "results", f"LF_s{a.seed}.json")))
        for c, s in lf["contacts"][:k]: geo["sc"][c] = s
        model = SW.SWVolume(geo, [0, 90])
    opt = torch.optim.Adam(model.parameters(), a.lr); sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, a.steps)
    t0 = time.time(); curve = []
    for step in range(a.steps):
        if a.lobe == "LF": model.tau = float(np.exp(np.log(1.0) + (np.log(0.05) - np.log(1.0)) * step / (a.steps - 1)))
        obs, true = O.episodes(a.batch // 8 + 1, 40, rng)
        rel, newest, tgt = O.windows(obs, true, 40)
        pick = rng.choice(len(rel), a.batch, replace=False)
        pred = model(torch.tensor(rel[pick]) * SW.SCALE)
        mse = ((pred - torch.tensor(tgt[pick] - newest[pick]) * SW.SCALE) ** 2).mean()
        loss = mse + (LAM * torch.sigmoid(model.gate).sum() if a.lobe == "LF" else 0)
        opt.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_(model.parameters(), 1.0); opt.step(); sched.step()
        if step % 100 == 0 or step == a.steps - 1:
            extra = f" gates>0.5={int((torch.sigmoid(model.gate) > 0.5).sum())}" if a.lobe == "LF" else ""
            curve.append((step, mse.item())); print(a.lobe, a.seed, step, f"{mse.item():.5f}{extra}", flush=True)
    model.eval()
    res = dict(lobe=a.lobe, seed=a.seed, steps=a.steps, lr=a.lr, init=O.INIT, secs=round(time.time() - t0), curve=curve,
               err=O.evaluate(a.lobe, model, a.seed))
    if a.lobe == "LF":
        with torch.no_grad():
            g = torch.sigmoid(model.gate).numpy(); P = model.contact().numpy()
        order = np.argsort(-g)
        res.update(lam=LAM, gates=g.round(4).tolist(), contacts=[[int(c), int(P[c].argmax())] for c in order],
                   row_max=[float(P[c].max() / max(g[c], 1e-9)) for c in order], n_open=int((g > 0.5).sum()))
        for k in (2, 9):
            gk = dict(geo); gk["sc"] = geo["sc"].copy()
            for c, s in res["contacts"][:k]: gk["sc"][c] = s
            res[f"dist_top{k}"] = SW.path_lengths(gk)
    else:
        res.update(shortcuts=int((geo["sc"] < geo["N"]).sum()), dist=SW.path_lengths(geo), sc=geo["sc"].tolist())
    json.dump(res, open(os.path.join(HERE, "results", f"{a.lobe}_s{a.seed}.json"), "w"), indent=1)
    print(json.dumps(res["err"]))

if __name__ == "__main__":
    main()
