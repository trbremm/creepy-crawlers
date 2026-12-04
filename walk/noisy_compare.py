"""Parents vs busy-world fine-tunes, same test worlds (LOG 2026-12-04 10:30).
  python noisy_compare.py <skill> [<skill> ...]  -> results/skill_noisy_compare_<skill>.json
Parent = the brain the fine-tune started from (seek/listen: skill_<k>_<s>_cur, others skill_<k>_<s>); tested on the dot at levels 0/1/2/4
(100 worlds, the same seeds as the fine-tunes' own tests) and on leg set 1 at level 2 (30 worlds). The fine-tunes' numbers are read from their JSON."""
import os, sys, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import skills as S
for k in sys.argv[1:]:
    out = {}
    for s in (1, 2, 3):
        f = f'skill_{k}_{s}_cur' if k in ('seek', 'listen') else f'skill_{k}_{s}'; z = np.load(f'{HERE}/runs/{f}.npz'); b = S.Brain(int(z['H'])); th = z['theta']
        par = {f'dot_noise_{L}': S.test(b, th, k, noise=float(L))['score'] for L in (0, 1, 2, 4)}
        par['legs1_noise_2'] = S.test(b, th, k, seeds=range(200_000, 200_030), body='legs', legs=np.load(f'{HERE}/runs/target_legg_6_1.npz')['theta'], noise=2.0)['score']
        nz = json.load(open(f'{HERE}/results/skill_{k}_{s}_noisy.json'))['test']; noisy = {q: nz[q]['score'] for q in par}
        out[s] = dict(parent=f, parent_scores=par, noisy_scores=noisy); print(k, s, 'parent', ' '.join(f'{v:.1f}' for v in par.values()), '| noisy', ' '.join(f'{v:.1f}' for v in noisy.values()), flush=True)
    json.dump(out, open(f'{HERE}/results/skill_noisy_compare_{k}.json', 'w'), indent=1)
