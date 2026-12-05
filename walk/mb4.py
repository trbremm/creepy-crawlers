"""Unreliable lessons and the number of memory chambers (owner, 2026-12-05: "3 and 4" -> chamber count; follows mb3.py, where every taste told the
truth and every model sat at 99-100%, so chambers could not show their worth).
Hypothesis: when single lessons can lie, a memory must average over several tastes (slow) and still notice real flips (fast), so separate
fast and slow chambers should pay, and there should be a smallest number of chambers that captures most of the gain.
Same shared 59-number synapse rule and live streams as mb3.py, but each taste tells the truth only with probability PTRUE (default 0.75).
  KIND=multi N=4 SEED=1 python mb4.py   -> runs/mb4_<kind><N>_<seed>.pt, results/mb4_<kind><N>_<seed>.json
  one       single output, one shared forgetting rate
  hour      8 compartments (learned dopamine gates and read-out), ONE shared forgetting rate
  multi N   N compartments, EACH its own forgetting rate (started spread log-evenly from 0.25% to 27% per encounter); N = 2, 3, 4, 8
Exams (500 streams x 600 encounters, flips 2%): lessons true 90% / 75% / 60%; plus the all-true stream; right / last 200 / recovery."""
import os, json, time
import numpy as np, torch, torch.nn as nn, torch.nn.functional as Fn
from mbschool import HERE, DEV, E, kc_layer, kc
from mb_live import stream, score


class Unit(nn.Module):
    def __init__(s, kind, n=8):
        super().__init__(); s.net = nn.Sequential(nn.Linear(5, 8), nn.Tanh(), nn.Linear(8, 1)); s.gain = nn.Parameter(torch.tensor(1.0))
        n = 1 if kind == 'one' else n
        if kind == 'one': s.register_buffer('dg', torch.tensor([1.0])); s.register_buffer('ro', torch.tensor([1.0]))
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
    for name, pt in (('true90', 0.9), ('true75', 0.75), ('true60', 0.6), ('alltrue', 1.0)):
        X, D, Y, S, R = stream(B=B, seed=55, ptrue=pt); out[name] = score(m(X, D, J), Y, S, R)
    return out


def main():
    kind, n, seed, steps, ptrue = E('KIND', 'multi'), int(E('N', '8')), int(E('SEED', '1')), int(E('STEPS', '1500')), float(E('PTRUE', '0.75'))
    name = f'mb4_{kind}{n if kind != "one" else ""}_{seed}'
    if os.path.exists(f'{HERE}/results/{name}.json'): print('exists', name); return
    if DEV == 'cpu': torch.set_num_threads(1)
    torch.manual_seed(seed); m = Unit(kind, n).to(DEV); npar = sum(p.numel() for p in m.parameters()); opt = torch.optim.Adam(m.parameters(), 3e-3)
    J = kc_layer(200); t0 = time.time(); hist = []; rng = np.random.default_rng(seed)
    print(json.dumps(dict(kind=kind, n=n, seed=seed, steps=steps, ptrue=ptrue, nparams=npar, device=DEV)), flush=True)
    for it in range(steps + 1):
        if it % 250 == 0:
            X, D, Y, S, R = stream(B=200, T=300, seed=999, ptrue=ptrue)
            with torch.no_grad(): ev = score(m(X, D, J), Y, S, R)
            fg = m.forget().detach().cpu().numpy(); hist.append(dict(step=it, **ev, forget=fg.tolist()))
            print(f"step {it:5d}  live right {ev['right']:.0%}  recovery {ev['recovery_1']:.0%}  forgetting {fg.min():.3f}-{fg.max():.3f}  {time.time() - t0:5.0f}s", flush=True)
        if it == steps: break
        X, D, Y, S, R = stream(B=128, T=150, seed=int(rng.integers(1 << 30)), ptrue=ptrue)
        out = m(X, D, J); msk = (S == 1).float(); loss = (Fn.softplus(-out * Y) * msk).sum() / msk.sum()
        opt.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_(m.parameters(), 1.0); opt.step()
    torch.save(dict(state=m.state_dict(), kind=kind, n=n), f'{HERE}/runs/{name}.pt')
    ex = exams(m, J); comp = dict(forget=m.forget().tolist(), gates=m.dg.tolist(), readout=m.ro.tolist())
    json.dump(dict(config=dict(kind=kind, n=n, seed=seed, steps=steps, ptrue=ptrue, nparams=npar), history=hist, test=ex, compartments=comp, seconds=round(time.time() - t0)),
              open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    print(f'--- {name} ({npar} numbers): ' + '  '.join(f"{k}: right {v['right']:.1%} last200 {v['right_last_200']:.1%} rec {v['recovery_1']:.0%}" for k, v in ex.items())
          + '  forget ' + ' '.join(f'{x:.3f}' for x in comp['forget']), flush=True)


if __name__ == '__main__':
    main()
