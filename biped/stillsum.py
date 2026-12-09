"""Summary of STILL=1 evals: share up per case group, exact vs parts (1x-3x) vs ½x."""
import json, sys, numpy as np
for f in sys.argv[1:]:
    rows = json.load(open(f)); print(f)
    groups = {'walk (no push)': lambda r: not r.get('still') and r['push_N'] == 0, 'walk shoves': lambda r: not r.get('still') and r['push_N'] != 0,
              'still +shove': lambda r: r.get('still') and r['push_N'] > 0, 'still -shove (backward)': lambda r: r.get('still') and r['push_N'] < 0}
    for g in sorted({r['gains'] for r in rows}):
        rs = [r for r in rows if r['gains'] == g]; out = []
        for name, sel in groups.items():
            cell = []
            for lab, a in (('ex', lambda r: r['adder'] == 'exact'), ('1-3x', lambda r: r['adder'] == 'part' and r['m'] >= 1), ('½x', lambda r: r['adder'] == 'part' and r['m'] == .5)):
                x = [not r['fell'] for r in rs if sel(r) and a(r)]; cell.append(f'{lab} {np.mean(x):.2f}' if x else f'{lab} -')
            out.append(f'{name}: ' + ', '.join(cell))
        print(' ', g); [print('    ', o) for o in out]
