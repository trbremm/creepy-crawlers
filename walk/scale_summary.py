"""Pool the plan A crawler scaling runs: python scale_summary.py -> results/scale_leg_summary.md, results/scale_leg.png"""
import json, os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
NS, SEEDS = (4, 6, 8, 12, 16, 24), (1, 2, 3)
L = lambda N, s, m: json.load(open(f'{HERE}/results/scale_leg_{N}_{s}_{m}.json'))
zs = json.load(open(f'{HERE}/results/bellyscale_rescore.json'))


def g90(hist, level):
    for h in hist:
        if h['x'] >= level: return h['gen']
    return None


f = lambda v: ' / '.join('–' if a is None else (f'{a:.1f}' if isinstance(a, float) else str(a)) for a in v)
rows, D = [], {}
for N in NS:
    sc = [L(N, s, 'scratch') for s in SEEDS]; tu = [L(N, s, 'tune') for s in SEEDS]
    z = [zs[f'crawl_leg_6_{s}|{N}']['scaled'] for s in SEEDS]
    best = max(r['test']['x'] for r in sc)                                 # reference level: the best from-scratch run at this size
    d = dict(scr=[r['test']['x'] for r in sc], scrb=[r['test']['belly'] for r in sc], zero=[q['x'] for q in z], zerob=[q['belly'] for q in z],
             tun=[r['test']['x'] for r in tu], tunb=[r['test']['belly'] for r in tu],
             g_scr=[g90(r['history'], 0.9 * r['history'][-1]['x']) for r in sc], g_tun=[g90(r['history'], 0.9 * r['history'][-1]['x']) for r in tu],
             g_scr_abs=[g90(r['history'], 0.9 * best) for r in sc], g_tun_abs=[g90(r['history'], 0.9 * best) for r in tu],
             spg=float(np.mean([r['sec_per_gen'] for r in sc + tu])), best=best)
    D[N] = d
    rows.append(f"| {N} | {f(d['scr'])} | {f([round(100 * b) for b in d['scrb']])} | {f(d['zero'])} | {f(d['tun'])} | {f([round(100 * b) for b in d['tunb']])} | {f(d['g_scr'])} | {f(d['g_scr_abs'])} | {f(d['g_tun_abs'])} | {d['spg']:.1f} |")
md = ('| legs | scratch, m (seeds 1/2/3) | belly % | zero-shot from 6 legs, m | fine-tuned, m | belly % | scratch: gens to 90% of own final | scratch: gens to 90% of best scratch | fine-tune: gens to 90% of best scratch | s per generation |\n|' + '---|' * 10 + '\n' + '\n'.join(rows))
open(f'{HERE}/results/scale_leg_summary.md', 'w', encoding='utf-8').write(md + '\n'); print(md)
fig, ax = plt.subplots(1, 3, figsize=(15, 4.2))
for k, lab, c in (('scr', 'scratch', 'C0'), ('zero', 'zero-shot from 6 legs', 'C2'), ('tun', 'fine-tuned from 6 legs', 'C1')):
    for i in range(3): ax[0].plot(NS, [D[N][k][i] for N in NS], 'o', color=c, alpha=.5)
    ax[0].plot(NS, [np.mean(D[N][k]) for N in NS], '-', color=c, label=lab)
ax[0].set_xlabel('legs'); ax[0].set_ylabel('metres in 6 s (20 test seeds)'); ax[0].legend(); ax[0].set_title('score against body size (dots = seeds, line = mean)')
for k, lab, c in (('g_scr_abs', 'scratch', 'C0'), ('g_tun_abs', 'fine-tune', 'C1')):
    for i in range(3): ax[1].plot(NS, [D[N][k][i] if D[N][k][i] is not None else 210 for N in NS], 'o', color=c, alpha=.6, label=lab if i == 0 else None)
ax[1].axhline(200, color='grey', ls=':'); ax[1].set_xlabel('legs'); ax[1].set_ylabel('generations to 90% of the best scratch score'); ax[1].legend(); ax[1].set_title('effort (dots above the line = never reached)')
for m, c in (('scratch', 'C0'), ('tune', 'C1')):
    for N in NS:
        for s in SEEDS:
            h = L(N, s, m)['history']; ax[2].plot([q['gen'] for q in h], [q['x'] for q in h], color=plt.get_cmap('viridis')(NS.index(N) / 5), ls='-' if m == 'scratch' else ':', lw=1)
ax[2].set_xlabel('generation'); ax[2].set_ylabel('metres in 6 s'); ax[2].set_title('learning curves (dark = few legs, light = many; dotted = fine-tune)')
fig.tight_layout(); fig.savefig(f'{HERE}/results/scale_leg.png', dpi=110)
