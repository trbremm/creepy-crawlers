"""Controls for the composition claims (owner's request; REVIEW.md 2026-12-01 05:15 priority 2).
Question: when three slabs composed side by side reach low error on mixed scenes, is that because they are the three
*family* volumes (composition), or would any three slabs do (ensemble / capacity / the trainable seam layers)?

Partner sets, always three slabs bottom to top:
  families      still | osc | ship  (this replicate's parents, seeds 10r+0..2)
  still x3      the still parent of this replicate and of the other two replicates (likewise osc x3, ship x3)
  random x3     frozen randomly initialised slabs (spatial.Layers init), same depths as the family slabs: a reservoir.
                Tests whether the trained features matter at all.
  ship+random   ship kept on top; still and osc replaced by random slabs of the same depths.
Compositions (all trained on mixed scenes, scored at every step count in CK to show convergence):
  PART=grow:  each slab pruned on its own family (mixgrow.prune, TOL), 2 new layers grown at each seam, heal (as mixgrow).
              Random slabs are not pruned (nothing to prune them on); they get the depth of the pruned family slab.
  PART=fresh: no parents: 4, 8 or 16 fresh layers (grown-layer init, wo = 0), everything trained (REVIEW 05:50).
  PART=side:  full 16-layer slabs side by side; 'heal' (biases + read-out) and 'readout' (read-out only).
Run from this folder:  REP=0 PART=grow DEV=cuda python controls.py  -> results/controls_<part>_rep<r>.json (never overwrites)"""
import json, os, time
import numpy as np, torch
import spatial as S
import mixgrow as MG
torch.set_num_threads(1)
REP, F3 = MG.REP, MG.F3
PART = os.environ.get('PART', 'grow'); CK = [int(x) for x in os.environ.get('CK', '600,2000,5000').split(',')]
seeds = lambda i: [10 * ((REP + k) % 3) + i for k in range(3)]   # this replicate's seed first
PAR = {f: [torch.load(f'runs/sp_{f}_{s}.pt') for s in seeds(i)] for i, f in enumerate(F3)}
rnd = lambda D, k: S.params(S.Layers(D, 5000 + 100 * REP + k))
OUT = dict(rep=REP, part=PART, checks=CK, tol=MG.TOL, seeds={f: seeds(i) for i, f in enumerate(F3)}, prune={}, cond={})
t0 = time.time()


def sets(slab):
    """slab(f, j): family f's j-th volume (j = 0 is this replicate's)."""
    fam = [slab(f, 0) for f in F3]; Ds = [Q['b'].shape[0] for Q in fam]
    out = {'families': fam}
    for f in F3: out[f'{f} x3'] = [slab(f, j) for j in range(3)]
    out['random x3'] = [rnd(D, k) for k, D in enumerate(Ds)]
    out['ship+random'] = [rnd(Ds[0], 0), rnd(Ds[1], 1), fam[2]]
    return out


def run(name, C, M=None, mode='heal'):
    v, ntrain = MG.fit(C, M, mode, 'mixed', steps=max(CK), checks=CK)
    OUT['cond'][name] = dict(layers=v.D, trained_params=ntrain, mode=mode, checks={k: s['act'] for k, s in v.checks.items()})
    print(f'  {name:32s} D={v.D:2d} trained={ntrain:5d} | mixed at ' +
          ', '.join(f"{k}: {s['act']['mixed']:.2f}" for k, s in v.checks.items()) +
          f" | at {max(CK)}: " + ' '.join(f"{f} {x:.2f}" for f, x in v.checks[max(CK)]['act'].items() if f != 'mixed') +
          f' | {time.time() - t0:5.0f}s', flush=True)


print(f'== controls, rep {REP}, part {PART}, checkpoints {CK}; seeds {OUT["seeds"]}; % wrong on active cells')
if PART == 'grow':
    PR = {}
    for f in F3:
        for j, Pp in enumerate(PAR[f]):
            PR[f, j], info = MG.prune(Pp, f); OUT['prune'][f'{f}_{seeds(F3.index(f))[j]}'] = info
            print(f"  pruned {f} seed {seeds(F3.index(f))[j]:2d}: kept {info['n_kept']:2d}/16, band length {info['band_len']}", flush=True)
    for name, slabs in sets(lambda f, j: PR[f, j]).items():
        run(f'{name} pruned+grow2|heal', *MG.compose(slabs, G=2))
elif PART == 'fresh':   # REVIEW 05:50: grown layers only, no parent slabs. Initialised like grown layers (wo = 0), all trained.
    for D in (4, 8, 16):
        C = S.params(S.Layers(D, 7000 + 100 * REP + D)); C['wo'][:] = 0; C['down'][0] = 0; C['up'][-1] = 0
        run(f'fresh {D} layers alone|all', C, mode='all')
elif PART == 'side':
    for mode in ['heal', 'readout']:
        for name, slabs in sets(lambda f, j: PAR[f][j]).items():
            run(f'{name} side|{mode}', MG.compose(slabs)[0], mode=mode)

os.makedirs('results', exist_ok=True)
path = f'results/controls_{PART}_rep{REP}.json'; n = 1
while os.path.exists(path): path = f'results/controls_{PART}_rep{REP}_{n}.json'; n += 1
json.dump(OUT, open(path, 'w')); print('wrote', path, f'({time.time() - t0:.0f}s)')
