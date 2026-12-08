"""Summary of the final antenna runs (fresh worlds W0 = 900000, 8 mixes x 8 worlds, DECAY 0.97) -> library/results/antscan/final_summary.{json,txt}.
Paired comparison: for each arm, the share of the 64 (mix, world) days in which it ate more / less than no antenna."""
import os, json, glob
import numpy as np
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'results', 'antscan')
rows = []; base = None
fs = sorted(glob.glob(f'{D}/arena_*_final*.json'))
data = {os.path.basename(f)[6:-5]: json.load(open(f)) for f in fs}
none = data.get('none_final')
def key(r): return (r['mix'], r['world'])
nb = {key(r): r['eaten'] for r in none['rows']} if none else {}
lines = [f"{'arm':70s} {'food':>6s} {'95% ci':>13s} {'stuck':>6s} {'touch':>6s} {'>none':>6s} {'<none':>6s} days"]
out = {}
for k, d in data.items():
    e = np.array([r['eaten'] for r in d['rows']]); st = np.mean([r['stuck'] for r in d['rows']]); tc = np.mean([r['touching'] for r in d['rows']])
    rng = np.random.default_rng(0); bs = [rng.choice(e, len(e)).mean() for _ in range(2000)]; lo, hi = np.percentile(bs, [2.5, 97.5])
    better = np.mean([r['eaten'] > nb[key(r)] for r in d['rows']]) if nb else None; worse = np.mean([r['eaten'] < nb[key(r)] for r in d['rows']]) if nb else None
    out[k] = dict(food=float(e.mean()), ci=[float(lo), float(hi)], stuck=float(st), touching=float(tc), better_than_none=better, worse_than_none=worse, days=len(e), flen=d['flen'], phase=d['phase'], scan=d['scan'])
    lines.append(f"{k:70s} {e.mean():6.2f} {lo:6.2f}-{hi:5.2f} {st:6.3f} {tc:6.3f} {better:6.2f} {worse:6.2f} {len(e)}")
json.dump(out, open(f'{D}/final_summary.json', 'w'), indent=1); open(f'{D}/final_summary.txt', 'w').write('\n'.join(lines) + '\n'); print('\n'.join(lines))
