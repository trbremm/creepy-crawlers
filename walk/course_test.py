"""Score saved millipede runs on every course kind (world.py), 20 fresh layouts each, without training.
python course_test.py <run> [<run> ...]  (env REACH, TAG, WORKERS) -> results/course_test_<TAG>.json"""
import sys, os, json, numpy as np, multiprocessing as mp
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import milli_es

if __name__ == '__main__':
    reach = float(os.environ['REACH']) if os.environ.get('REACH') else None; out = {}
    with mp.Pool(int(os.environ.get('WORKERS', '4'))) as pool:
        for run in sys.argv[1:]:
            z = np.load(f'{HERE}/runs/{run}.npz', allow_pickle=True); r = {}
            for ck in ('flat', 'posts', 'gaps', 'mixed', 'wall'): r[ck] = milli_es.score(pool, z['theta'], 300, 10, stiff=bool(z['stiff']), course=ck, reach=reach, seeds=range(200_000, 200_020))
            out[run] = r; print(run.ljust(34) + ' '.join(f"{k} {v['x']:5.1f} m (fell {v['fell']:.0%})" for k, v in r.items()), flush=True)
    json.dump(dict(reach=reach, runs=out), open(f"{HERE}/results/course_test_{os.environ.get('TAG', 'x')}.json", 'w'), indent=1)
