"""Summarise avg_eval reruns on fresh clouds (density audit, log 2026-12-12).
  python library/density_sweep_summary.py [folder-prefix]   (default avg_eval_1212_c)
Reads library/results/<prefix>*/<part>.json (one folder per cloud draw), prints per part the min-max over draws for each
setting under the averaged rule, and writes library/results/density_sweep_1212.json."""
import os, sys, json, glob
from collections import defaultdict
HERE = os.path.dirname(os.path.abspath(__file__))
PREFIX = sys.argv[1] if len(sys.argv) > 1 else 'avg_eval_1212_c'
KEYS = {'relay': 'followed_12', 'body': 'followed_alone_12', 'invert': 'followed_alone_12', 'seek': 'rmse_late1',
        'antenna': 'rmse_late1', 'mult': 'rmse_late1', 'nangle': 'cos_rmse', 'angle': 'gain_rmse', 'leg': 'walk_ratio'}
SETTINGS = ('m0.5', 'm1', 'm1j', 'm2', 'm3')


def main():
    sys.path.insert(0, HERE); import lib
    folders = sorted(glob.glob(f'{HERE}/results/{PREFIX}*'))
    table = defaultdict(lambda: defaultdict(list))
    for f in folders:
        for p in glob.glob(f'{f}/*.json'):
            d = json.load(open(p)); name = d['part']; job = lib.meta(name)['job']; key = KEYS[job]
            for s in SETTINGS:
                v = d['settings'].get(f'{s}_avg')
                if v is not None: table[name][s].append(v[key])
                if s in ('m0.5', 'm2', 'm3') and f'{s}_sum' in d['settings']: table[name][s + '_sum'].append(d['settings'][f'{s}_sum'][key])
    out = {}
    for name in sorted(table):
        job = lib.meta(name)['job']; key = KEYS[job]
        out[name] = dict(job=job, measure=key, higher_is_better=key.startswith('followed') or key == 'walk_ratio',
                         draws=len(folders), ready=bool(lib.meta(name).get('ready')),
                         **{s: [round(min(v), 3), round(max(v), 3)] for s, v in table[name].items()})
        r = out[name]
        print(f"{name:22} {job:7} {key:18} ready={int(r['ready'])} " + '  '.join(f"{s} {r[s][0]:.2f}-{r[s][1]:.2f}" for s in SETTINGS if s in r)
              + ('   (summed rule ½x ' + f"{r['m0.5_sum'][0]:.2f}-{r['m0.5_sum'][1]:.2f})" if 'm0.5_sum' in r else ''))
    json.dump(dict(folders=[os.path.basename(f) for f in folders], parts=out), open(f'{HERE}/results/density_sweep_1212.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
