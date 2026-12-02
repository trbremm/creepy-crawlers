"""Pool the plan A worm scaling runs: python scale_chain_summary.py [body] -> results/scale_seg_<body>_summary.md, scale_seg_<body>.png, scale_seg_<body>_zeroshot.json"""
import json, os, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import chain, scale_chain
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
body = sys.argv[1] if len(sys.argv) > 1 else 'worm'
NS, SEEDS = (6, 8, 12, 16, 24, 32, 48), (1, 2, 3)
L = lambda N, s, m: json.load(open(f'{HERE}/results/scale_seg_{body}_{N}_{s}_{m}.json'))
zp = f'{HERE}/results/scale_seg_{body}_zeroshot.json'
if os.path.exists(zp): Z = json.load(open(zp))
else:
    Z = {}
    for s in SEEDS:
        th = np.load(f'{HERE}/runs/chain_seg_{body}_12_{s}.npz', allow_pickle=True)['theta']
        for N in NS: Z[f'{s}|{N}'] = dict(**scale_chain.ev(chain.make('seg', N), th, N, body, 300, range(200_000, 200_020)), **chain.wave('seg', th, N, body))
    json.dump(Z, open(zp, 'w'), indent=1)


def g90(hist, level):
    for h in hist:
        if h['x'] >= level: return h['gen']
    return None


f = lambda v, p=2: ' / '.join('–' if a is None else (f'{a:.{p}f}' if isinstance(a, float) else str(a)) for a in v)
rows, D = [], {}
for N in NS:
    sc = [L(N, s, 'scratch') for s in SEEDS]; tu = [L(N, s, 'tune') for s in SEEDS]; z = [Z[f'{s}|{N}'] for s in SEEDS]; best = max(r['test']['x'] for r in sc)
    d = dict(scr=[r['test']['x'] for r in sc], zero=[q['x'] for q in z], tun=[r['test']['x'] for r in tu], lag_s=[r['test']['lag'] for r in sc], lag_z=[q['lag'] for q in z], lag_t=[r['test']['lag'] for r in tu],
             g_scr=[g90(r['history'], 0.9 * best) for r in sc], g_tun=[g90(r['history'], 0.9 * best) for r in tu], spg=float(np.mean([r['sec_per_gen'] for r in sc + tu])))
    D[N] = d
    rows.append(f"| {N} | {f(d['scr'])} | {f(d['zero'])} | {f(d['tun'])} | {f(d['lag_s'], 3)} | {f(d['lag_z'], 3)} | {f(d['lag_t'], 3)} | {f(d['g_scr'])} | {f(d['g_tun'])} | {d['spg']:.1f} |")
md = ('| links | scratch, body lengths (seeds 1/2/3) | zero-shot from 12 links | fine-tuned | lag per link: scratch | zero-shot | fine-tuned | scratch: gens to 90% of best scratch | fine-tune: same level | s per generation |\n|' + '---|' * 10 + '\n' + '\n'.join(rows))
open(f'{HERE}/results/scale_seg_{body}_summary.md', 'w', encoding='utf-8').write(md + '\n'); sys.stdout.reconfigure(encoding='utf-8'); print(md)
fig, ax = plt.subplots(1, 3, figsize=(15, 4.2))
for j, (ks, yl) in enumerate(((('scr', 'zero', 'tun'), 'body lengths in 6 s'), (('lag_s', 'lag_z', 'lag_t'), 'wave lag per link (cycles)'))):
    for k, lab, c in zip(ks, ('scratch', 'zero-shot from 12 links', 'fine-tuned from 12 links'), ('C0', 'C2', 'C1')):
        for i in range(3): ax[j].plot(NS, [D[N][k][i] for N in NS], 'o', color=c, alpha=.5)
        ax[j].plot(NS, [np.mean(D[N][k]) for N in NS], '-', color=c, label=lab)
    ax[j].set_xlabel('links'); ax[j].set_ylabel(yl); ax[j].legend(); ax[j].set_xscale('log')
ax[0].plot(NS, [np.mean(D[N]['scr']) * N / 12 for N in NS], 'k:', label='scratch, in 12-link lengths'); ax[0].legend(); ax[0].set_title(f'{body}: score against body length')
for m in ('scratch', 'tune'):
    for N in NS:
        for s in SEEDS:
            h = L(N, s, m)['history']; ax[2].plot([q['gen'] for q in h], [q['x'] for q in h], color=plt.get_cmap('viridis')(NS.index(N) / 6), ls='-' if m == 'scratch' else ':', lw=1)
ax[2].set_xlabel('generation'); ax[2].set_ylabel('body lengths'); ax[2].set_title('learning curves (dark = short, light = long; dotted = fine-tune)')
fig.tight_layout(); fig.savefig(f'{HERE}/results/scale_seg_{body}.png', dpi=110)
