"""Learned imagination, stage 1: my own body (owner 2026-12-04 23:01, "a learned imagination ... a small local rule that predicts the
next moment from this moment plus what I'm doing"; stage 1 = predict where my segments will be next from my commands).

Data: motor babbling on the real (MuJoCo) tentacle with muscle pairs: every muscle's activation follows its own slow random walk
(Ornstein-Uhlenbeck, held phases and quick changes mixed, co-contraction varied), suckers off, no objects. One sample per control
tick (0.02 s): joint angles q, speeds qd, activations (aR, aL) -> next q, qd.
Model: one shared segment rule (the same numbers for every segment, as the brains): each segment sees its own q, qd, absolute angle
(sin, cos), its two activations and its radius (a body property it can feel); R rounds of messages along the chain (each segment
hears its neighbours' last messages); it outputs its own change of q and qd. Trained on one-step changes, then on 10-step roll-outs
(its own predictions fed back), so it has to carry the arm's state.
Tests on held-out babbling and on n = 16 (untrained): one-step error and 1 s roll-out error (50 steps) of the joint angles (rad) and
of the tip (cm), against "nothing changes" and "keeps its speed".
  python tentimag.py            (SEED, NEP train episodes, R message rounds)"""
import os, sys, json, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import tentacle as tt
import torch
E = os.environ.get
torch.set_num_threads(int(E('THREADS', '1')))
TICK, DT = 10, 0.02
L = tt.LENGTH


def babble(seed, n=8, secs=6.0):
    rng = np.random.default_rng(seed); T = tt.Tentacle(n, muscles=True, floor=False); T.reset(rng.normal(0, 0.2, n) * 8 / n)
    nt = int(secs / DT); a = rng.uniform(0, 1, 2 * n); mu = rng.uniform(0, 1, 2 * n); tau = rng.choice([0.1, 0.3, 1.0]); X = []
    for t in range(nt):
        if rng.random() < 0.02: mu = rng.uniform(0, 1, 2 * n); tau = rng.choice([0.1, 0.3, 1.0])
        a = np.clip(a + (mu - a) * DT / tau + rng.normal(0, 0.15, 2 * n) * np.sqrt(DT / tau), 0, 1)
        q, qd = T.d.qpos[:n].copy(), T.d.qvel[:n].copy(); T.step(a, np.zeros(n), TICK)
        X.append(np.concatenate([q, qd, a[:n], a[n:], T.d.qpos[:n], T.d.qvel[:n]]))
    return np.array(X)   # (nt, 6n)


def tip(q, n):
    """tip x, z from joint angles (batch, n)"""
    a = np.cumsum(q, -1); sl = L / n
    return np.stack([-sl * np.sin(a).sum(-1), tt.BASEZ - sl * np.cos(a).sum(-1)], -1)


class Imag(torch.nn.Module):
    def __init__(self, R=3, M=4, H=64):
        super().__init__(); self.R, self.M = R, M
        self.enc = torch.nn.Sequential(torch.nn.Linear(7, H), torch.nn.Tanh(), torch.nn.Linear(H, H), torch.nn.Tanh())
        self.msg = torch.nn.Sequential(torch.nn.Linear(H + 2 * M, H), torch.nn.Tanh(), torch.nn.Linear(H, H + 2 * M))
        self.out = torch.nn.Linear(H, 2)

    def forward(self, q, qd, aR, aL, rad):
        """all (batch, n) -> predicted next q, qd"""
        a = torch.cumsum(q, -1); x = torch.stack([q / tt.JMAX, torch.tanh(qd / 5), torch.sin(a), torch.cos(a), aR, aL, rad], -1)
        h = self.enc(x); B, n, _ = h.shape; up = torch.zeros(B, n, self.M); dn = torch.zeros(B, n, self.M)
        for _ in range(self.R):
            above = torch.cat([torch.zeros(B, 1, self.M), dn[:, :-1]], 1); below = torch.cat([up[:, 1:], torch.zeros(B, 1, self.M)], 1)
            o = self.msg(torch.cat([h, above, below], -1)); h = h + o[..., :h.shape[-1]]; up, dn = o[..., -2 * self.M:-self.M], o[..., -self.M:]
        d = self.out(h); return q + 0.05 * d[..., 0], qd + 1.0 * d[..., 1]


def split(X, n):
    return [torch.tensor(X[..., i * n:(i + 1) * n], dtype=torch.float32) for i in range(6)]


def rollout(model, X, n, k):
    """X: (B, k+1, 6n) windows; feed predictions back for k steps; returns predicted q (B, k, n) and true q"""
    q, qd, aR, aL, _, _ = split(X, n); rad = torch.tensor(tt.radii(n) / tt.R0, dtype=torch.float32).expand(X.shape[0], n)
    pq, pqd = q[:, 0], qd[:, 0]; P = []
    for t in range(k):
        pq, pqd = model(pq, pqd, aR[:, t], aL[:, t], rad); P.append(pq)
    return torch.stack(P, 1), torch.tensor(X[:, 1:k + 1, :n], dtype=torch.float32)   # true q at t+1.. is q of the next rows


def windows(eps, k, rng, count):
    W = []
    for _ in range(count):
        X = eps[rng.integers(len(eps))]; s = rng.integers(0, len(X) - k - 1); W.append(X[s:s + k + 1])
    return np.array(W)


def evaluate(model, eps, n, k=50):
    rng = np.random.default_rng(1); Wn = windows(eps, k, rng, 400)
    with torch.no_grad(): P, Tq = rollout(model, Wn, n, k)
    P, Tq = P.numpy(), Tq.numpy(); q0 = Wn[:, 0, :n]; qd0 = Wn[:, 0, n:2 * n]
    static = np.repeat(q0[:, None], k, 1); speed = q0[:, None] + qd0[:, None] * DT * np.arange(1, k + 1)[None, :, None]
    f = lambda A: dict(step1_rad=float(np.abs(A[:, 0] - Tq[:, 0]).mean()), roll1s_rad=float(np.abs(A[:, -1] - Tq[:, -1]).mean()),
                       roll1s_tip_cm=float(100 * np.hypot(*(tip(A[:, -1], n) - tip(Tq[:, -1], n)).T).mean()))
    return dict(model=f(P), nothing_changes=f(static), keeps_its_speed=f(speed))


def main():
    seed, nep, R = int(E('SEED', '1')), int(E('NEP', '300')), int(E('R', '3')); t0 = time.time(); torch.manual_seed(seed)
    NS = [int(x) for x in E('NS', '8').split(',')]   # segment counts trained on (NS=8,16: one rule for both)
    name = f'timag_body_{seed}' + ('' if NS == [8] else '_n' + '_'.join(map(str, NS)))
    tr = {nn: [babble(seed * 10_000 + 1000 * nn + i, n=nn) for i in range(nep // len(NS))] for nn in NS}
    tests = {nn: [babble(900_000 + 1000 * nn + i, n=nn) for i in range(40)] for nn in (8, 12, 16, 24)}; te = tests[8]
    print(f'data {sum(len(x) for v in tr.values() for x in v)} samples, {time.time() - t0:.0f}s', flush=True)
    model = Imag(R=R); opt = torch.optim.Adam(model.parameters(), lr=1e-3); rng = np.random.default_rng(seed); hist = []
    for phase, k, steps in (('one-step', 1, 3000), ('roll-out 10', 10, 3000)):
        for it in range(steps):
            n = NS[it % len(NS)]; Wb = windows(tr[n], k, rng, 128); P, Tq = rollout(model, Wb, n, k)
            _, qd, _, _, _, _ = split(Wb, n); loss = ((P - Tq) ** 2).mean() / 0.01 ** 2
            opt.zero_grad(); loss.backward(); opt.step()
            if it % 500 == 0:
                ev = evaluate(model, te, 8); hist.append(dict(phase=phase, it=it, loss=float(loss.detach()), **{k_: v for k_, v in ev['model'].items()}))
                print(phase, it, f'loss {float(loss):.3f}', json.dumps(ev['model']), f'{time.time() - t0:.0f}s', flush=True)
    out = {f'n{nn}': evaluate(model, tests[nn], nn) for nn in (8, 12, 16, 24)}
    torch.save(model.state_dict(), f'{HERE}/runs/{name}.pt')
    json.dump(dict(seed=seed, nep=nep, R=R, trained_on=NS, nparams=sum(p.numel() for p in model.parameters()), history=hist, test=out, seconds=round(time.time() - t0)), open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    print('---', name, json.dumps(out), flush=True)


if __name__ == '__main__': main()
