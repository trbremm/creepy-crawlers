"""Read out what the learned plasticity rule does (LOG 2026-12-05, mushroom-body school, prediction 6).
  python mb_inspect.py   -> results/mb_rules.json, results/mb_rules.png
For each trained rule: the effective change of one synapse after a dopamine trial, w_new = (1 - decay) * w + dw(k, w, d, v), as a function of
its old weight w, for an active (k = 1) and a silent (k = 0) Kenyon cell, with dopamine +1 / -1. The output v is set to what the synapse sees in a
typical episode (v = w * 20 * gain: about 20 active cells share the same weight; rough). An 'add' rule gives lines of slope 1 shifted by +-c;
an 'overwrite' rule gives flat lines (w_new independent of w)."""
import glob, json, os
import numpy as np, torch
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from mbschool import Rule, HERE

W = torch.linspace(-3, 3, 61)
out = {}; files = sorted(glob.glob(f'{HERE}/runs/mb_rule*_[0-9].pt'))
fig, axs = plt.subplots(1, len(files), figsize=(3.2 * len(files), 3.2), sharey=True, squeeze=False)
for ax, f in zip(axs[0], files):
    name = os.path.basename(f)[:-3]; m = Rule(); m.load_state_dict(torch.load(f, map_location='cpu')['state']); m.eval()
    keep = 1 - torch.sigmoid(m.decay).item(); r = dict(decay=1 - keep, gain=m.gain.item())
    with torch.no_grad():
        for k in (1.0, 0.0):
            for d in (1.0, -1.0):
                kk = torch.full_like(W, k); dd = torch.full_like(W, d); v = W * 20 * m.gain
                dw = m.net(torch.stack([kk, W, dd, v, dd * kk], 1))[:, 0]; wn = keep * W + dw
                slope = float(np.polyfit(W.numpy(), wn.numpy(), 1)[0]); at0 = float(wn[30])
                r[f'k{int(k)}_d{int(d):+d}'] = dict(slope=round(slope, 3), w_new_at_w0=round(at0, 3))
                ax.plot(W, wn, ('-' if k else ':'), color=('#b5651d' if d > 0 else '#3b6ea5'), lw=2 if k else 1.2,
                        label=f"{'active' if k else 'silent'}, dopamine {int(d):+d}")
    ax.plot(W, W, color='0.8', lw=0.8, zorder=0); ax.set_title(name, fontsize=9); ax.set_xlabel('old weight'); ax.grid(alpha=0.3)
    out[name] = r
axs[0][0].set_ylabel('new weight after one dopamine trial'); axs[0][-1].legend(fontsize=7)
fig.tight_layout(); fig.savefig(f'{HERE}/results/mb_rules.png', dpi=130)
json.dump(out, open(f'{HERE}/results/mb_rules.json', 'w'), indent=1)
for n, r in out.items():
    print(n, f"decay {r['decay']:.3f}", '  '.join(f"{k}: slope {v['slope']:+.2f}, from 0 -> {v['w_new_at_w0']:+.2f}" for k, v in r.items() if k.startswith('k')))
