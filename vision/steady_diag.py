"""Why is the optomotor steadying reflex weak? (vision/PLAN_flyvision.md next step 1; Director thread "Direct the vision ladder", 12-12)

Runs the drum board of vision/optomotor.py (same episodes, frozen F and G, eye s1 2x, cells 2x) and splits the slip during the drum's own
turning by ticks since the drum last changed speed: 'transient' (0-19 ticks after a change) and 'settled' (20+ ticks). Also the settled
ratio slip/|drum| per arm. If settled slip is near zero the reflex is right but late (latency); if it stays large the reflex's size is wrong.
  python -B vision/steady_diag.py   -> results/steady_diag.json"""
import os, sys, json
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import optomotor as OM


def since_change(d):
    s = np.zeros_like(d, dtype=int)
    for t in range(1, d.shape[1]): s[:, t] = np.where(d[:, t] != d[:, t - 1], 0, s[:, t - 1] + 1)
    return s


def split(V, d):
    sc = since_change(d); on = (np.arange(d.shape[1])[None] < 150) & (d != 0)
    out = {}
    for name, m in (('transient', on & (sc < 20)), ('settled', on & (sc >= 20))):
        out[f'{name}_slip'] = float(np.abs(V)[m].mean()); out[f'{name}_drum'] = float(np.abs(d)[m].mean())
        out[f'{name}_ratio'] = out[f'{name}_slip'] / out[f'{name}_drum']
        out[f'{name}_signed_ratio'] = float((V[m] * np.sign(d[m])).mean() / np.abs(d[m]).mean())   # >0: scene still slides with the drum
    prof = [float(np.abs(V)[on & (sc == k)].mean() / np.abs(d)[on & (sc == k)].mean()) for k in range(0, 40, 2)]
    out['profile_ratio_every2'] = [round(p, 3) for p in prof]; return out


def main():
    res = {}
    for s in (1, 2, 3):
        pf = torch.load(f'{HERE}/runs/eff_fwd_s{s}.pt'); pg = torch.load(f'{HERE}/runs/eff_inv_s{s}.pt')
        fir = torch.tensor(json.load(open(f'{HERE}/results/eff_fwd_s{s}.json'))['fir'], dtype=torch.float32)
        rng = np.random.default_rng(4242 + 2 + 1); d, c = OM.episodes(rng)
        for K in (0.5, 1.0, 2.0):
            OM.K = K
            for arm in ('none', 'raw', 'copy', 'fir'):
                if arm == 'none' and K != 1.0: continue
                V, W, U = OM.run(arm, False, pf, pg, fir, d, c, 's1', 2.0, 2.0, seed=12)
                r = split(V, d); res[f's{s}_K{K:g}_{arm}'] = r
                print(f's{s} K{K:g} {arm:5s}', {k: v for k, v in r.items() if 'ratio' in k}, flush=True)
    json.dump(res, open(f'{HERE}/results/steady_diag.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
