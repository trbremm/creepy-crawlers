"""Mushroom body with compartments: two hemispheres and an hourglass (owner, 2026-12-05: "Two hemispheres could be good for reversing",
"Or a volume in shape of an hour glass"). Same episodes, exams and shared 59-number synapse rule as mbschool.py; only the output side changes.
  KIND=pair SEED=1 python mb2.py   (KIND pair | hour; REV=1 practises reversals as in mbschool.py)  -> runs/mb_<kind>[_rev]_<seed>.pt, results/...json
  pair  two compartments, approach and avoid: each sees dopamine with its own sign (+d, -d); behaviour = approach - avoid. Push-pull, nothing learned
        beyond the shared rule.
  hour  an hourglass: 200 Kenyon cells (wide) -> a waist of 8 compartments (narrow) -> one behaviour read-out. Each compartment learns its dopamine
        gate (how strongly and with which sign it hears dopamine) and its read-out weight; the synapse rule is still one shared rule.
The fly: Kenyon cells in the calyx (wide), bundled through the peduncle (narrow), splitting into lobes of ~15 compartments, each with its own
dopamine neurons and output neurons; approach and avoid compartments oppose each other."""
import os, json, time
import numpy as np, torch, torch.nn as nn, torch.nn.functional as Fn
from mbschool import HERE, DEV, E, kc_layer, kc, episodes, exam


class Comp(nn.Module):
    def __init__(s, kind):
        super().__init__(); s.net = nn.Sequential(nn.Linear(5, 8), nn.Tanh(), nn.Linear(8, 1)); s.decay = nn.Parameter(torch.tensor(-4.0)); s.gain = nn.Parameter(torch.tensor(1.0))
        if kind == 'pair': s.register_buffer('dg', torch.tensor([1.0, -1.0])); s.register_buffer('ro', torch.tensor([1.0, -1.0]))
        else: s.dg = nn.Parameter(torch.randn(8)); s.ro = nn.Parameter(torch.randn(8) * 0.5)
    def forward(s, X, D, J=None, mode='rule'):
        J = J if J is not None else kc_layer(200); B, T, _ = X.shape; n = s.dg.shape[0]; w = torch.zeros(B, n, J.shape[0], device=X.device); outs = []
        for t in range(T):
            k = kc(J, X[:, t])[:, None, :].expand(B, n, -1); v = (w * k).sum(2) * s.gain; outs.append((v * s.ro).sum(1))
            d = D[:, t:t + 1] * s.dg                                                                  # each compartment hears dopamine through its own gate
            f = torch.stack([k, w, d[..., None].expand_as(k), v[..., None].expand_as(k), d[..., None] * k], 3)
            w = (1 - torch.sigmoid(s.decay)) * w + s.net(f)[..., 0] * (D[:, t] != 0).float()[:, None, None]
        return torch.stack(outs, 1)


def main():
    kind, seed, steps, rev = E('KIND', 'pair'), int(E('SEED', '1')), int(E('STEPS', '3000')), int(E('REV', '0')); name = f'mb_{kind}{"_rev" if rev else ""}_{seed}'
    if os.path.exists(f'{HERE}/results/{name}.json'): print('exists', name); return
    torch.manual_seed(seed); m = Comp(kind).to(DEV); n = sum(p.numel() for p in m.parameters()); opt = torch.optim.Adam(m.parameters(), 3e-3)
    J = kc_layer(200); t0 = time.time(); hist = []; g = torch.Generator().manual_seed(seed)
    print(json.dumps(dict(kind=kind, seed=seed, steps=steps, nparams=n, device=DEV, rev=rev)), flush=True)
    for it in range(steps + 1):
        K = 2 if it < 0.3 * steps else 4
        if it % 500 == 0: ev = exam(m, 500, K=4, reversal=True); hist.append(dict(step=it, **ev)); print(f"step {it:5d}  right (K=4) {ev['acc']:.0%}, after a reversal {ev['acc_after_reversal']:.0%}  {time.time() - t0:5.0f}s", flush=True)
        if it == steps: break
        X, D, Y, S = episodes(128, K, reversal=bool(rev and K == 4 and it % 2), gen=g); out = m(X, D, J)
        loss = (Fn.softplus(-out * Y) * (S > 0)).sum() / (S > 0).sum(); opt.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_(m.parameters(), 1.0); opt.step()
    torch.save(dict(state=m.state_dict(), kind=kind), f'{HERE}/runs/{name}.pt')
    ex = dict(trained_K4=exam(m, K=4), K12=exam(m, K=12), reversal_K4=exam(m, K=4, reversal=True), reversal_K12=exam(m, K=12, reversal=True),
              long_gap_20=exam(m, K=4, gap=20), no_feedback_leak_check=exam(m, K=4, nofeedback=True), kenyon_400_K12=exam(m, M=400, K=12))
    extra = dict(dopamine_gates=m.dg.tolist(), readout=m.ro.tolist())
    json.dump(dict(config=dict(kind=kind, seed=seed, steps=steps, nparams=n, rev=rev), history=hist, test=ex, compartments=extra, seconds=round(time.time() - t0)),
              open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    print(f'--- {name} ({n} numbers): ' + '  '.join(f'{k}: ' + ', '.join(f'{kk} {vv:.0%}' for kk, vv in v.items()) for k, v in ex.items()), flush=True)


if __name__ == '__main__':
    main()
