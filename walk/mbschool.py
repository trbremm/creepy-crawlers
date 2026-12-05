"""Learning in the moment: a mushroom-body school (owner chose "Learning in the moment", LOG 2026-12-05).
Lesson under test: can ONE shared local learning rule (each synapse changes from what it sees locally + a dopamine pulse) learn new associations
in one shot during an episode, and keep working with more odours, more Kenyon cells, and reversals it never trained on?
  KIND=rule SEED=1 python mbschool.py   (KIND rule | gru)          -> runs/mb_<kind>_<seed>.pt, results/mb_<kind>_<seed>.json
  REV=1  every other K=4 training batch also practises a reversal (name gets _rev); default: reversals are never practised
  python mbschool.py hand                the hand three-factor rule and no plasticity (no training)  -> results/mb_hand.json
Episode: K fresh random odours (20-number patterns + noise sd 0.15 at each presentation), each secretly good (+1) or bad (-1), new every episode.
First each odour once WITH a dopamine pulse (its valence), in random order; then each odour twice WITHOUT feedback, shuffled; the answer is the
sign of the output (approach / avoid). Score = share right on the no-feedback trials. Training: K = 2 for the first 30%, then 4.
Unit: odours -> 200 Kenyon cells through a FIXED random wiring, top 10% active (sparse, as in the fly) -> one output neuron with plastic synapses
(start at 0 every episode). After each trial every synapse changes by the SAME rule: a tiny net on [its Kenyon cell's activity, its weight,
dopamine, the output, dopamine x activity] -> change (8 hidden units; ~60 numbers), plus a learned decay.
Controls: hand three-factor rule (change = activity x dopamine); no plasticity; gru (a plain recurrent net, 64 units, sees odour + dopamine).
Exams (2000 episodes): trained (K = 4); K = 12; 400 Kenyon cells (rule and hand only); reversal (after the tests, each odour's meaning flips and is
announced once by dopamine; tested again); long gap (20 random distractor odours between learning and testing); no-feedback leak check."""
import os, sys, json, time
import numpy as np, torch, torch.nn as nn, torch.nn.functional as Fn
HERE = os.path.dirname(os.path.abspath(__file__))
E = os.environ.get
DEV = 'cuda' if torch.cuda.is_available() and not E('CPU') else 'cpu'
DIN, NOISE = 20, 0.15


def kc_layer(M, seed=777):
    g = torch.Generator().manual_seed(seed); return (torch.randn(M, DIN, generator=g) / np.sqrt(DIN)).to(DEV)


def kc(J, x, frac=0.1):
    a = x @ J.T; k = max(1, int(frac * J.shape[0])); th = a.topk(k, dim=1).values[:, -1:]; return (a >= th).float()


def episodes(B, K, reversal=False, gap=0, nofeedback=False, gen=None):
    """-> odours (B, T, DIN), dopamine (B, T), valence target (B, T), scored mask (B, T)"""
    g = gen; R = lambda *s: torch.rand(*s, generator=g)
    od = torch.randn(B, K, DIN, generator=g); val = torch.where(R(B, K) < 0.5, -1.0, 1.0)
    seq, dop, tgt, sc = [], [], [], []
    def add(idx, d, t, s, odv=None):
        o = od[torch.arange(B), idx] if odv is None else odv; seq.append(o + NOISE * torch.randn(B, DIN, generator=g)); dop.append(d); tgt.append(t); sc.append(s)
    # learning: each odour once with dopamine, in random order
    order = torch.stack([torch.randperm(K, generator=g) for _ in range(B)])
    for j in range(K):
        i = order[:, j]; v = val[torch.arange(B), i]; add(i, torch.zeros(B) if nofeedback else v, v, torch.zeros(B))
    for _ in range(gap):                                                                        # distractors: unrelated odours, no dopamine
        add(None, torch.zeros(B), torch.zeros(B), torch.zeros(B), odv=torch.randn(B, DIN, generator=g))
    tests = torch.stack([torch.randperm(2 * K, generator=g) % K for _ in range(B)])
    for j in range(2 * K):
        i = tests[:, j]; v = val[torch.arange(B), i]; add(i, torch.zeros(B), v, torch.ones(B))
    if reversal:
        val = -val; order = torch.stack([torch.randperm(K, generator=g) for _ in range(B)])
        for j in range(K): i = order[:, j]; v = val[torch.arange(B), i]; add(i, v, v, torch.zeros(B))
        tests = torch.stack([torch.randperm(2 * K, generator=g) % K for _ in range(B)])
        for j in range(2 * K): i = tests[:, j]; v = val[torch.arange(B), i]; add(i, torch.zeros(B), v, 2 * torch.ones(B))   # 2 = after the reversal
    st = lambda L: torch.stack(L, 1).to(DEV); return st(seq), st(dop), st(tgt), st(sc)


class Rule(nn.Module):
    """Shared local plasticity rule on every synapse (Kenyon cell -> output)."""
    def __init__(s): super().__init__(); s.net = nn.Sequential(nn.Linear(5, 8), nn.Tanh(), nn.Linear(8, 1)); s.decay = nn.Parameter(torch.tensor(-4.0)); s.gain = nn.Parameter(torch.tensor(1.0))
    def forward(s, X, D, J=None, mode='rule'):
        J = J if J is not None else kc_layer(200); B, T, _ = X.shape; w = torch.zeros(B, J.shape[0], device=X.device); outs = []
        for t in range(T):
            k = kc(J, X[:, t]); v = (w * k).sum(1) * s.gain; outs.append(v); d = D[:, t]
            if mode == 'rule':
                f = torch.stack([k, w, d[:, None].expand_as(k), v[:, None].expand_as(k), d[:, None] * k], 2); dw = s.net(f)[..., 0]
                w = (1 - torch.sigmoid(s.decay)) * w + dw * (d[:, None] != 0).float()        # changes only when dopamine arrives
            elif mode == 'hand': w = w + k * d[:, None]                                         # three-factor: activity x dopamine
        return torch.stack(outs, 1)


class GRU(nn.Module):
    def __init__(s): super().__init__(); s.g = nn.GRU(DIN + 1, 64, batch_first=True); s.o = nn.Linear(64, 1)
    def forward(s, X, D, J=None, mode=None):   # the output for a trial must not see that trial's own dopamine: shift dopamine by one step
        Dp = torch.cat([torch.zeros_like(D[:, :1]), D[:, :-1]], 1); return s.o(s.g(torch.cat([X, Dp[..., None]], 2))[0])[..., 0]


@torch.no_grad()
def exam(m, n=2000, mode='rule', M=200, **kw):
    X, D, Y, S = episodes(n, gen=torch.Generator().manual_seed(9090), **kw); out = m(X, D, kc_layer(M), mode) if mode != 'gru' else m(X, D)
    right = (torch.sign(out) == Y).float() + 0.5 * (out == 0).float(); r = dict(acc=float(right[S == 1].mean()))
    if (S == 2).any(): r['acc_after_reversal'] = float(right[S == 2].mean())
    return r


def main():
    kind, seed, steps = E('KIND', 'rule'), int(E('SEED', '1')), int(E('STEPS', '3000')); rev = int(E('REV', '0')); name = f'mb_{kind}{"_rev" if rev else ""}_{seed}'
    if os.path.exists(f'{HERE}/results/{name}.json'): print('exists', name); return
    torch.manual_seed(seed); m = (Rule() if kind == 'rule' else GRU()).to(DEV); n = sum(p.numel() for p in m.parameters()); opt = torch.optim.Adam(m.parameters(), 3e-3)
    J = kc_layer(200); t0 = time.time(); hist = []; g = torch.Generator().manual_seed(seed); mode = 'rule' if kind == 'rule' else 'gru'
    print(json.dumps(dict(kind=kind, seed=seed, steps=steps, nparams=n, device=DEV, rev=rev)), flush=True)
    for it in range(steps + 1):
        K = 2 if it < 0.3 * steps else 4
        if it % 500 == 0: ev = exam(m, 500, mode=mode, K=4); hist.append(dict(step=it, **ev)); print(f"step {it:5d}  right on no-feedback trials (K=4) {ev['acc']:.0%}  {time.time() - t0:5.0f}s", flush=True)
        if it == steps: break
        X, D, Y, S = episodes(128, K, reversal=bool(rev and K == 4 and it % 2), gen=g); out = m(X, D, J, mode) if kind == 'rule' else m(X, D)
        loss = (Fn.softplus(-out * Y) * (S > 0)).sum() / (S > 0).sum(); opt.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_(m.parameters(), 1.0); opt.step()
    torch.save(dict(state=m.state_dict(), kind=kind), f'{HERE}/runs/{name}.pt')
    ex = dict(trained_K4=exam(m, mode=mode, K=4), K12=exam(m, mode=mode, K=12), reversal_K4=exam(m, mode=mode, K=4, reversal=True),
              long_gap_20=exam(m, mode=mode, K=4, gap=20), no_feedback_leak_check=exam(m, mode=mode, K=4, nofeedback=True))
    if kind == 'rule': ex['kenyon_400'] = exam(m, mode=mode, M=400, K=4); ex['kenyon_400_K12'] = exam(m, mode=mode, M=400, K=12)
    json.dump(dict(config=dict(kind=kind, seed=seed, steps=steps, nparams=n, rev=rev), history=hist, test=ex, seconds=round(time.time() - t0)), open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    print(f'--- {name} ({n} numbers): ' + '  '.join(f'{k}: ' + ', '.join(f'{kk} {vv:.0%}' for kk, vv in v.items()) for k, v in ex.items()), flush=True)


def hand():
    m = Rule().to(DEV); out = {}
    for mode in ('hand', 'none'):
        r = dict(trained_K4=exam(m, mode=mode, K=4), K12=exam(m, mode=mode, K=12), reversal_K4=exam(m, mode=mode, K=4, reversal=True), long_gap_20=exam(m, mode=mode, K=4, gap=20),
                 kenyon_400_K12=exam(m, mode=mode, M=400, K=12), no_feedback_leak_check=exam(m, mode=mode, K=4, nofeedback=True))
        out[mode] = r; print(f'--- {mode}: ' + '  '.join(f'{k}: ' + ', '.join(f'{kk} {vv:.0%}' for kk, vv in v.items()) for k, v in r.items()), flush=True)
    json.dump(out, open(f'{HERE}/results/mb_hand.json', 'w'), indent=1)


if __name__ == '__main__':
    hand() if len(sys.argv) > 1 and sys.argv[1] == 'hand' else main()
