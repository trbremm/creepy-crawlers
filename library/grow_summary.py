"""Table of library/grow_survey.py results: share of the skill kept per arm (median and range over lineages).
  python library/grow_summary.py [TAG]   -> prints, and writes results/grow_survey/summary<TAG>.md"""
import os, sys, json, glob
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = f'{HERE}/results/grow_survey'
TAG = sys.argv[1] if len(sys.argv) > 1 else ''
ARMS = ('keep', 'smooth', 'sleep_self', 'reset_then_task', 'keep_then_task', 'sleep_self_then_task', 'gated')


def kept(d, a):
    if a == 'gated':   # internal gate (no teacher): sleep on the past self only if its behaviour sits further from the grown genome than the small genome does
        a = 'sleep_self_then_task' if d['learned_vs_grown'] > d['small_vs_grown'] else 'reset_then_task'
    den = d['reset'] - d['relearn']; return (d['reset'] - d[a]) / den if abs(den) > 1e-12 else float('nan')


def main():
    lines = []
    for kappa in ('0.5', '1'):
        lines.append(f'\n### KAPPA = {kappa} ({"a new skill: squash one axis per slice" if kappa == "0.5" else "nothing new: only the sample's own losses"})\n')
        for key in ('grow_1x', 'grow_2x', 'shrink_half'):
            files = sorted(glob.glob(f'{OUT}/*_k{kappa}{TAG}.json'))
            if not files: continue
            d0 = json.load(open(files[0]))['lineages'][0][key]; arms = [a for a in ARMS if a in d0 or (a == 'gated' and 'learned_vs_grown' in d0)]
            lines.append(f'\n**{key}** (skill kept = (reset - arm) / (reset - relearn at that size); 1 = as good as learning there, 0 = genome only, < 0 worse than genome)\n')
            lines.append('| part | reset err | relearn err | ' + ' | '.join(arms) + ' |'); lines.append('|---' * (3 + len(arms)) + '|')
            allv = {a: [] for a in arms}
            for f in files:
                R = json.load(open(f)); ds = [r[key] for r in R['lineages']]
                cells = []
                for a in arms:
                    v = [kept(d, a) for d in ds]; allv[a] += v
                    cells.append(f'{np.median(v):+.2f} [{min(v):+.2f}, {max(v):+.2f}]')
                lines.append(f"| {R['part']} | {np.mean([d['reset'] for d in ds]):.4f} | {np.mean([d['relearn'] for d in ds]):.4f} | " + ' | '.join(cells) + ' |')
            lines.append('| all (median, count > 0.5) | | | ' + ' | '.join(f'{np.median(allv[a]):+.2f} ({sum(x > 0.5 for x in allv[a])}/{len(allv[a])})' for a in arms) + ' |')
        fs = [r['small']['fine_share'] for f in sorted(glob.glob(f'{OUT}/*_k{kappa}{TAG}.json')) for r in json.load(open(f))['lineages']]
        if fs: lines.append(f'\nShare of the small cloud\'s learned gain variance beyond harmonics 0-2: median {np.median(fs):.2f} [{min(fs):.2f}, {max(fs):.2f}] over {len(fs)} lineages\n')
    txt = '\n'.join(lines); print(txt); open(f'{OUT}/summary{TAG}.md', 'w').write(txt)


if __name__ == '__main__':
    main()
