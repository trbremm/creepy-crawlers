"""Short- and long-term memory in the mushroom body (owner, 2026-12-05: "I was thinking of starting with long term short term memory").
Follows the live-stream result (LOG 2026-12-05 18:10): the forgetting rate set the stability-flexibility trade-off, and shape mattered little
because all compartments had to forget at the same speed. The fly has fast- and slow-forgetting compartments side by side.
All models are trained directly on live streams (mb_live.stream: chunks of 150 encounters from zero weights, flips 2%, new odours 0.5%,
tasting 30%; loss on encounters whose current meaning has been tasted) with the same shared 59-number synapse rule.
  KIND=multi SEED=1 python mb3.py   (KIND one | pair | hour | multi)  -> runs/mb3_<kind>_<seed>.pt, results/mb3_<kind>_<seed>.json
  one    single output, one shared forgetting rate
  pair   approach / avoid compartments, one shared forgetting rate
  hour   8-compartment hourglass, one shared forgetting rate
  multi  8-compartment hourglass, EACH compartment its own forgetting rate (started spread from 0.25% to 27% per encounter)
Exams (500 streams x 600 encounters): standard (flips 2%), calm (0.5%), volatile (5%); right / last 200 / stale / recovery as mb_live.py."""
import os, json, time
import numpy as np, torch, torch.nn as nn, torch.nn.functional as Fn
from mbschool import HERE, DEV, E, kc_layer, kc
from mb_live import stream, score


class Unit(nn.Module):
    def __init__(s, kind):
        super().__init__(); s.net = nn.Sequential(nn.Linear(5, 8), nn.Tanh(), nn.Linear(8, 1)); s.gain = nn.Parameter(torch.tensor(1.0))
        n = {'one': 1, 'pair': 2}.get(kind, 8)
        if kind in ('one', 'pair'): s.register_buffer('dg', torch.tensor([1.0, -1.0][:n])); s.register_buffer('ro', torch.tensor([1.0, -1.0][:n]))
        else: s.dg = nn.Parameter(torch.randn(n)); s.ro = nn.Parameter(torch.randn(n) * 0.5)
        s.decay = nn.Parameter(torch.linspace(-6.0, -1.0, n) if kind == 'multi' else torch.tensor(-4.0))
    def forget(s): return torch.sigmoid(s.decay).expand(s.dg.shape[0])
    def forward(s, X, D, J):
        B, T, _ = X.shape; n = s.dg.shape[0]; w = torch.zeros(B, n, J.shape[0], device=X.device); keep = (1 - s.forget())[None, :, None]; outs = []
        for t in range(T):
            k = kc(J, X[:, t])[:, None, :].expand(B, n, -1); v = (w * k).sum(2) * s.gain; outs.append((v * s.ro).sum(1))
            d = D[:, t:t + 1] * s.dg
            f = torch.stack([k, w, d[..., None].expand_as(k), v[..., None].expand_as(k), d[..., None] * k], 3)
            w = keep * w + s.net(f)[..., 0] * (D[:, t] != 0).float()[:, None, None]
        return torch.stack(outs, 1)


@torch.no_grad()
def exams(m, J, B=500):
    out = {}
    for name, pf in (('standard', 0.02), ('calm', 0.005), ('volatile', 0.05)):
        X, D, Y, S, R = stream(B=B, pflip=pf, seed=55); out[name] = score(m(X, D, J), Y, S, R)
    return out


def main():
    kind, seed, steps = E('KIND', 'multi'), int(E('SEED', '1')), int(E('STEPS', '1500')); name = f'mb3_{kind}_{seed}'
    if os.path.exists(f'{HERE}/results/{name}.json'): print('exists', name); return
    if DEV == 'cpu': torch.set_num_threads(1)                                                    # several CPU runs side by side
    torch.manual_seed(seed); m = Unit(kind).to(DEV); n = sum(p.numel() for p in m.parameters()); opt = torch.optim.Adam(m.parameters(), 3e-3)
    J = kc_layer(200); t0 = time.time(); hist = []; rng = np.random.default_rng(seed)
    print(json.dumps(dict(kind=kind, seed=seed, steps=steps, nparams=n, device=DEV)), flush=True)
    for it in range(steps + 1):
        if it % 250 == 0:
            X, D, Y, S, R = stream(B=200, T=300, seed=999)
            with torch.no_grad(): ev = score(m(X, D, J), Y, S, R)
            fg = m.forget().detach().cpu().numpy(); hist.append(dict(step=it, **ev, forget=fg.tolist()))
            print(f"step {it:5d}  live right {ev['right']:.0%}  recovery {ev['recovery_1']:.0%}  forgetting {fg.min():.3f}-{fg.max():.3f}  {time.time() - t0:5.0f}s", flush=True)
        if it == steps: break
        X, D, Y, S, R = stream(B=128, T=150, seed=int(rng.integers(1 << 30)))
        out = m(X, D, J); msk = (S == 1).float(); loss = (Fn.softplus(-out * Y) * msk).sum() / msk.sum()
        opt.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_(m.parameters(), 1.0); opt.step()
    torch.save(dict(state=m.state_dict(), kind=kind), f'{HERE}/runs/{name}.pt')
    ex = exams(m, J); comp = dict(forget=m.forget().tolist(), gates=m.dg.tolist(), readout=m.ro.tolist())
    json.dump(dict(config=dict(kind=kind, seed=seed, steps=steps, nparams=n), history=hist, test=ex, compartments=comp, seconds=round(time.time() - t0)),
              open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    print(f'--- {name} ({n} numbers): ' + '  '.join(f"{k}: right {v['right']:.0%} last200 {v['right_last_200']:.0%} rec {v['recovery_1']:.0%}/{v['recovery_3']:.0%} stale {v['stale_right']:.0%}" for k, v in ex.items())
          + '  forget ' + ' '.join(f'{x:.3f}' for x in comp['forget']), flush=True)


if __name__ == '__main__':
    main()
