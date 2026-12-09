"""Fruit fly (perfect eyes) with shelf adders (old random port rings / even port rings) and field adders, at 1/2x and 1x. Reads the logs here."""
import json, glob, os, collections, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); acc = collections.defaultdict(list)
for fn in sorted(glob.glob(f'{HERE}/fly_*_s*.log')):
    arm = os.path.basename(fn).split('_')[1]
    for l in open(fn):
        if l.startswith('{'):
            r = json.loads(l[:l.rindex('}') + 1])
            if r['m'] in (0.5, 1.0): acc[(arm, r['m'], r['seed'])].append((r['eaten'], r['crashes']))
for arm in ('old', 'even', 'field'):
    for m in (0.5, 1.0):
        cells = [(s, np.mean([e for e, c in acc[(arm, m, s)]]), sum(c for e, c in acc[(arm, m, s)]), len(acc[(arm, m, s)])) for s in (1, 2, 3)]
        print(f'{arm:6s} m{m}: ' + '  '.join(f's{s} {e:5.1f} fruit ({n} worlds, {c} crashes)' for s, e, c, n in cells))
