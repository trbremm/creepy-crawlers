"""Re-score trained millipede volumes on every body shape (shapes.py) with the current physics (belly drag proportional to
belly area since 2026-12-01 22:30). python shape_rescore.py <run> [<run> ...] -> results/shape_rescore_<date tag>.json"""
import sys, os, json, numpy as np, multiprocessing as mp
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import milli_es, shapes

if __name__ == '__main__':
    out = {}; tag = os.environ.get('TAG', 'area')
    with mp.Pool(4) as pool:
        for run in sys.argv[1:]:
            z = np.load(f'{HERE}/runs/{run}.npz', allow_pickle=True); st = bool(z['stiff']); r = {}
            for fam in shapes.FAMILIES: r[fam] = milli_es.score(pool, z['theta'], 300, 10, stiff=st, shape=shapes.family(fam, 10), seeds=range(200_000, 200_010))
            rs = [milli_es.score(pool, z['theta'], 300, 10, stiff=st, shape=shapes.random_shape(np.random.default_rng(900_000 + j), 10), seeds=range(200_000, 200_004)) for j in range(20)]
            r['random_heldout'] = dict(x=float(np.mean([q['x'] for q in rs])), belly=float(np.mean([q['belly'] for q in rs])))
            out[run] = r; print(run.ljust(32) + ' '.join(f"{r[f]['x']:6.1f}" for f in list(shapes.FAMILIES) + ['random_heldout']), flush=True)
    json.dump(out, open(f'{HERE}/results/shape_rescore_{tag}.json', 'w'), indent=1)
