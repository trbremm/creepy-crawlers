"""Pool the walking runs: python analyze.py [kinds...] [TAG=main]
For each kind and seed 1-3 reads results/es_<kind>_K2_<seed>.json and runs/…npz and writes
  results/<tag>_summary.md    table of the 20-fresh-seed scores + gait numbers
  results/<tag>_curves.png    evaluation distance and episode length against search steps
  results/<tag>_gait.png      foot-contact raster of one test episode per run
  results/<tag>_gait.json     the gait numbers
Gait numbers come from 5 test episodes (seeds 300000-300004) of the best parameters:
  duty R / L   fraction of time each foot is on the ground
  both / none  fraction of time with both feet / no foot on the ground
  step Hz      touchdowns per second, per foot (mean of the two)
  lag          left touchdown's position inside the right foot's stride (0.5 = alternating, 0 or 1 = feet together)"""
import sys, os, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import controllers as C, es
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
SEEDS = (1, 2, 3)


def onsets(c):
    return np.nonzero((c[1:] > 0.5) & (c[:-1] < 0.5))[0] + 1


def gait(path, seeds=range(300_000, 300_005)):
    z = np.load(path, allow_pickle=True); s = z['spec']; ctrl = C.make(str(s[0]), bool(s[1]), int(s[2]), int(s[3]))
    rows, first = [], None
    for sd in seeds:
        r = es.rollout(ctrl, z['best'], sd, record=True); tr = r['trace']; cr, cl = tr[:, 2], tr[:, 3]; T = len(tr) * C.DT
        if first is None: first = tr
        onr, onl = onsets(cr), onsets(cl); lags = []
        for a, b in zip(onr[:-1], onr[1:]):
            m = onl[(onl >= a) & (onl < b)]
            if len(m): lags.append((m[0] - a) / (b - a))
        rows.append(dict(steps=r['steps'], dist=r['dist'], speed=r['speed'], dutyR=cr.mean(), dutyL=cl.mean(), both=(cr * cl).mean(),
                         none=((1 - cr) * (1 - cl)).mean(), hz=(len(onr) + len(onl)) / 2 / T,
                         lag=float(np.mean(lags)) if lags else np.nan, lag_sd=float(np.std(lags)) if lags else np.nan, strides=len(lags)))
    out = {k: float(np.nanmean([r[k] for r in rows])) for k in rows[0]}
    out['strides'] = int(sum(r['strides'] for r in rows))
    return out, first


def main():
    args = [a for a in sys.argv[1:] if '=' not in a]; kinds = args or ['mlp', 'cpg', 'sine', 'cpgfix']
    tag = dict(a.split('=') for a in sys.argv[1:] if '=' in a).get('TAG', 'main')
    R, G, TR = {}, {}, {}
    for k in kinds:
        for s in SEEDS:
            p = f'{HERE}/results/es_{k}_K2_{s}.json'
            if not os.path.exists(p): continue
            R[k, s] = json.load(open(p)); G[k, s], TR[k, s] = gait(f'{HERE}/runs/es_{k}_K2_{s}.npz')
    L = ['| controller | params | seed | distance (min) | length | full of 20 | std return | speed m/s | duty R / L | both / none | step Hz | lag (sd, strides) |',
         '|---|---|---|---|---|---|---|---|---|---|---|---|']
    for (k, s), r in R.items():
        f, g = r['final_test'], G[k, s]
        L.append(f"| {k} | {r['config']['nparams']} | {s} | {f['dist_mean']:.1f} ({f['dist_min']:.1f}) | {f['len_mean']:.0f} | {f['full_episodes']} | {f['ret_mean']:.0f} | "
                 f"{g['speed']:.2f} | {g['dutyR']:.2f} / {g['dutyL']:.2f} | {g['both']:.2f} / {g['none']:.2f} | {g['hz']:.2f} | {g['lag']:.2f} ({g['lag_sd']:.2f}, {g['strides']}) |")
    L += ['', '| controller | runs | distance, mean over seeds (each seed) | length (each) | full episodes of 20 (each) |', '|---|---|---|---|---|']
    for k in kinds:
        fs = [R[k, s]['final_test'] for s in SEEDS if (k, s) in R]
        if fs: L.append(f"| {k} | {len(fs)} | {np.mean([f['dist_mean'] for f in fs]):.1f} ({', '.join('%.1f' % f['dist_mean'] for f in fs)}) | "
                        f"{np.mean([f['len_mean'] for f in fs]):.0f} ({', '.join('%.0f' % f['len_mean'] for f in fs)}) | {', '.join(str(f['full_episodes']) for f in fs)} |")
    open(f'{HERE}/results/{tag}_summary.md', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
    json.dump({f'{k}_{s}': g for (k, s), g in G.items()}, open(f'{HERE}/results/{tag}_gait.json', 'w'), indent=1)

    col = dict(zip(kinds, ['#1f77b4', '#d62728', '#2ca02c', '#9467bd', '#ff7f0e', '#8c564b']))
    fig, ax = plt.subplots(1, 2, figsize=(12, 4))
    for (k, s), r in R.items():
        h = r['history']; x = [e['steps'] / 1e6 for e in h]
        ax[0].plot(x, [e['eval_dist'] for e in h], color=col[k], lw=1, alpha=.8, label=k if s == min(q for kk, q in R if kk == k) else None)
        ax[1].plot(x, [e['eval_len'] for e in h], color=col[k], lw=1, alpha=.8)
    ax[0].set_ylabel('distance in the episode (m), 5 fixed evaluation seeds'); ax[1].set_ylabel('episode length (steps, 1,000 = full)')
    for a in ax: a.set_xlabel('search steps (millions)'); a.grid(alpha=.3)
    ax[0].legend(); fig.suptitle('Walker2d-v5, evolution strategies, one line per seed'); fig.tight_layout(); fig.savefig(f'{HERE}/results/{tag}_curves.png', dpi=110); plt.close(fig)

    keys = list(TR); fig, ax = plt.subplots(len(keys), 1, figsize=(11, 0.75 * len(keys) + 0.8), sharex=True)
    for a, (k, s) in zip(np.atleast_1d(ax), keys):
        tr = TR[k, s]; t = np.arange(len(tr)) * C.DT
        a.fill_between(t, 1.1, 1.9, where=tr[:, 2] > .5, color='#d62728', step='mid'); a.fill_between(t, 0.1, 0.9, where=tr[:, 3] > .5, color='#1f77b4', step='mid')
        a.set_yticks([0.5, 1.5]); a.set_yticklabels(['L', 'R']); a.set_ylim(0, 2); a.set_xlim(0, 8); a.set_ylabel(f'{k} {s}', rotation=0, ha='right', va='center', labelpad=25)
        a.axvline(len(tr) * C.DT, color='k', lw=1)
    np.atleast_1d(ax)[-1].set_xlabel('time (s); bars = foot on the ground (red right, blue left); black line = episode end'); fig.tight_layout()
    fig.savefig(f'{HERE}/results/{tag}_gait.png', dpi=110); plt.close(fig)


if __name__ == '__main__':
    main()
