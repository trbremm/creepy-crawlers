"""Plastic inhibition for the chooser ring (owner 12-13 02:09: "We used plasticity before, it could help with inhibition"; log 2026-12-13 02:10).

The chooser part (neurons/chooser_school.py, typed inhibitory pool) stays FROZEN. Each point's link from the inhibitory pool carries a slow
trace written by its own traffic (neurons/plastic.py Rule, as the habituation links):
    gp_i_eff = gp_i (1 + tanh s_i),   s_i <- (1 - lam) s_i + eta (a pre post + b pre + c post)
pre = the pool (colsum of inhibitory rates), post = the listener's rate ((h + 1) / 2; inhibitory points: their rate). Only the rule's five
constants are schooled; start a = b = c = 0 is the shelf ring exactly.
  RUN=<checkpoint> SEED=1 STEPS=300 python neurons/chooser_plastic.py        -> neurons/runs/plpool_<run>_s<seed>.pt (+ results json)
  HOLDW=1 TAGP=_hold ...: adds a hold term (the arrow must not turn from SET_TRAIN to TON) to the school loss
  RUN=<checkpoint> RULE=<saved rule or 'none'> python neurons/chooser_plastic.py test"""
import os, sys, json, time, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import typed as TY, plastic as PL, chooser_school as CS
torch.set_num_threads(int(os.environ.get('THREADS', '1')))
RUN = os.environ.get('RUN', 'chooser_i4pool_colsum_wta_s1_cont_cont_set4_cont_more')
SEED, STEPS, BATCH, LR = int(os.environ.get('SEED', '1')), int(os.environ.get('STEPS', '300')), int(os.environ.get('BATCH', '16')), float(os.environ.get('LR', '0.03'))
CS.SET_TRAIN = int(os.environ.get('SET_TRAIN', '4'))
HOLDW, TAGP = float(os.environ.get('HOLDW', '0')), os.environ.get('TAGP', '')


def hold_loss(o):
    """HOLDW arm: penalise the ring arrow's turning between consecutive ticks from SET_TRAIN to TON (unit arrows; ties included)"""
    tot = 0.0
    for j in range(CS.NSC):
        t0 = j * (CS.TON + CS.TOFF); a = CS.arrow(o[:, t0 + CS.SET_TRAIN:t0 + CS.TON]); u = a / (a.norm(dim=-1, keepdim=True) + 0.05)
        tot = tot + ((u[:, 1:] - u[:, :-1]) ** 2).sum(-1).mean()
    return tot / CS.NSC


class PlasticPoolRing(TY.TypedRing):
    def __init__(self, p, N, m=1.0, rng=None, B=1, rule=None):
        super().__init__(p, N, m, rng, B); self.rule = rule; self.s = torch.zeros(B, self.n)

    def step(self, x, noise=0.0):
        h = self.h; drive = (x[:, self.col] * self.gin).sum(-1) + self.bias
        u = torch.where(self.inh, torch.relu(h) @ self.W.T, self.A * h + h @ self.W.T) + drive
        pool = self.pool(h)                                                   # [B, 1]
        gp = self.gp * (1 + torch.tanh(self.s)) if self.rule is not None else self.gp
        u = u + gp * pool
        a = torch.where(self.inh, torch.relu(torch.tanh(u)), torch.tanh(u))
        h = (1 - self.alpha) * h + self.alpha * a
        if noise: h = h + noise * torch.randn_like(h)
        h = torch.where(self.inh, h.clamp(min=0), h)
        if self.rule is not None:
            post = torch.where(self.inh, h, PL.rate(h)); self.s = self.rule.trace(self.s, pool, post)
        self.h = h; return self.readout(h)


def run(p, F, N, m, rng, rule, noise=0.0):
    R = PlasticPoolRing(p, N, m, rng, F.shape[0], rule); return torch.stack([R.step(F[:, t, :, None], noise) for t in range(F.shape[1])], 1), R


@torch.no_grad()
def test(p, rule, scn, N=16, B=96):
    sys.path.insert(0, os.path.join(HERE, '..', 'energy')); import chooser_heat as CH
    out = {}
    for m in (0.5, 1.0, 2.0, 3.0):
        F, Y = CS.episodes(B, N, np.random.default_rng(scn + N)); o, _ = run(p, F, N, m, np.random.default_rng(scn + 1 + N), rule)
        r = CS.judge(o, Y, N); f = CH.first_ticks(o, Y); r.update(settle_med=float(np.median(f)), never=float((f >= CS.TON).mean())); out[f'm{m:g}'] = r
    return out


def main():
    p = torch.load(f'{HERE}/runs/{RUN}.pt'); short = RUN.replace('chooser_i4pool_colsum_wta_', '')
    if sys.argv[1:] == ['test']:
        rv = os.environ.get('RULE', 'none'); rule = None
        if rv != 'none': rule = PL.Rule(); rule.load_state_dict(torch.load(f'{HERE}/runs/{rv}.pt'))
        res = {scn: test(p, rule, scn) for scn in (777, 900)}; print(json.dumps(res)); return
    torch.manual_seed(SEED); rng = np.random.default_rng(SEED + 4100); rule = PL.Rule(eta=0.05, lam=0.1)
    opt = torch.optim.Adam(rule.parameters(), lr=LR); t0 = time.time(); hist = []; name = f'plpool{TAGP}_{short}_s{SEED}'
    for step in range(1, STEPS + 1):
        N = int(rng.choice([12, 16, 20])); m = float(rng.choice([0.5, 0.75, 1, 2, 3])); F, Y = CS.episodes(BATCH, N, rng)
        o, _ = run(p, F, N, m, rng, rule, TY.W2.NOISE); loss = CS.loss_fn(o, Y, N) + (HOLDW * hold_loss(o) if HOLDW else 0.0)
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(rule.parameters(), 1.0); opt.step()
        if step % 25 == 0 or step == 1:
            hist.append(dict(step=step, loss=round(loss.item(), 5), rule=rule.describe()))
            print(f'{name} step {step} N {N} m {m} loss {loss.item():.4f} rule {rule.describe()} {time.time() - t0:.0f}s', flush=True)
    torch.save(rule.state_dict(), f'{HERE}/runs/{name}.pt')
    res = dict(name=name, run=RUN, seed=SEED, steps=STEPS, rule=rule.describe(), hist=hist,
               test={scn: test(p, rule, scn) for scn in (777, 900)}, shelf={scn: test(p, None, scn) for scn in (777, 900)},
               minutes=round((time.time() - t0) / 60, 1))
    json.dump(res, open(f'{HERE}/results/{name}.json', 'w'), indent=1); print(json.dumps(res['test']), flush=True)


if __name__ == '__main__':
    main()
