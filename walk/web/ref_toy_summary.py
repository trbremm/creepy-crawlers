"""Summary of walk/web/ref_toy_run.sh (the reference bug in the critters toy): food and deaths per build, paired by world.
  python walk/web/ref_toy_summary.py [spider]  -> prints, writes walk/web/results/ref_toy/summary_s<spider>.txt"""
import os, sys, json, glob
import numpy as np
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'results', 'ref_toy'); SP = sys.argv[1] if len(sys.argv) > 1 else '1'
R = {}
for f in glob.glob(f'{D}/*_s{SP}.json'):
    try: d = json.load(open(f))
    except ValueError: continue          # a run still writing
    R[(d['build'], d['bug'])] = {w['world']: w for w in d['worlds']}
lines = []
for bug in 'ABC':
    for b in ('before', 'now', 'ref', 'refnd'):
        w = R.get((b, bug))
        if not w: continue
        e = [x['eaten'] for x in w.values()]; died = [x['died'] for x in w.values() if x['died']]
        line = f'{bug} {b:7s} worlds {len(e)} food {np.mean(e):5.2f} died {len(died)} ' + str({c: died.count(c) for c in sorted(set(died))})
        if b != 'before' and R.get(('before', bug)):
            p = R[('before', bug)]; dd = np.array([w[k]['eaten'] - p[k]['eaten'] for k in w if k in p]); se = dd.std(ddof=1) / np.sqrt(len(dd))
            line += f' | vs before {dd.mean():+.2f}, 95% {dd.mean() - 1.96 * se:+.2f}..{dd.mean() + 1.96 * se:+.2f}'
        if b in ('ref', 'refnd') and R.get(('now', bug)):
            p = R[('now', bug)]; dd = np.array([w[k]['eaten'] - p[k]['eaten'] for k in w if k in p]); se = dd.std(ddof=1) / np.sqrt(len(dd))
            line += f' | vs now {dd.mean():+.2f}, 95% {dd.mean() - 1.96 * se:+.2f}..{dd.mean() + 1.96 * se:+.2f}'
        lines.append(line)
for b in ('before', 'now', 'ref', 'refnd'):
    ws = [x for bug in 'ABC' for x in (R.get((b, bug)) or {}).values()]
    if ws: lines.append(f'all {b:7s} worlds {len(ws)} food {np.mean([x["eaten"] for x in ws]):5.2f} died {sum(1 for x in ws if x["died"])}')
txt = '\n'.join(lines); print(txt); open(f'{D}/summary_s{SP}.txt', 'w').write(txt + '\n')
