"""Export the drum-mode touch skin (walk/tentskin_drum.py, PR 44) for the tentacle page, and a Python reference for the JS check.
  python tentacle_toy/feel_ref/export_drum.py [OUT_DIR] [--merge]
The skin's trained part is a local cell (8 pressure readings -> 16 tanh -> 2: pressed q and side) per skin cell, seeds 1-3 (178 numbers
each). The spread is not trained: the heat kernel of the skin chain (metric Laplacian, reflecting ends), here computed by numpy's eigh;
the page uses the closed form of the same eigenvectors (cosines), so the check also tests that.
Writes OUT_DIR/drum_weights.json and OUT_DIR/drum_ref16.json: for the 300 board touches of tskindrum_boards.json (n = 16), skin seed 1
at 2.5 cm and 1.25 cm: each touch's press depth and last skin reading (cells x 8), the skin's field per cell and per muscle segment; plus the held list of
tskindrum_boards.json n16_b1 (field bend cell 1, the page's) to compare with the JS grab. --merge adds the weights to the page's
feel.json under 'drum'."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); WALK = os.path.normpath(os.path.join(HERE, '..', '..')); sys.path.insert(0, WALK)
import numpy as np, torch
import tentskin_drum as D, tentskin as K, tentcomb as C, tentacle as tt
OUT = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else '/tmp/drumref'
os.makedirs(OUT, exist_ok=True)


def flat(sd): return {k.replace('.', '_'): [float('%.7g' % x) for x in v.detach().numpy().ravel()] for k, v in sd.items()}


W = dict(seeds={str(g): flat(D.load(g).state_dict()) for g in (1, 2, 3)}, KT=K.KT, W=K.W, L=tt.LENGTH, R0=tt.R0, R1=tt.R1, HS=float(K.tc.HS), S=0.025,
         note='drum touch skin (walk/tentskin_drum.py): local cell per skin cell, f(x) - f(0) -> q = |o0|, side = tanh(4 o1); spread by the heat kernel '
              'exp(t L) of the skin chain, t = W^2/2; field_x = sqrt(2 pi) W (q s side) K^T / (sum q s) / s; trained at S = 2.5 cm')
json.dump(W, open(f'{OUT}/drum_weights.json', 'w'), separators=(',', ':'))
if '--merge' in sys.argv:
    for f in (f'{WALK}/tentacle_toy/web/feel.json', f'{WALK}/../docs/tentacle/feel.json'):
        d = json.load(open(f)); d['drum'] = W; json.dump(d, open(f, 'w'), separators=(',', ':')); print('merged into', f)

n = 16; C.set_n(n); ps = C.touches(n, 300, 77_700 + n); sl = tt.LENGTH / n; ref = dict(touches=ps, spacings={})
for S in (0.025, 0.0125):
    rng = np.random.default_rng(1 + 900); X = []; dep = []
    for p in ps: dep.append(rng.uniform(0.004, 0.025)); X.append(K.episode(S, p['shape'], p['size'], p['rot'], (p['seg'] + p['along']) * sl, p['side'], dep[-1], rng)[-1:])
    Q = D.fields(D.load(1), S, X); Qs = K.to_segments(Q, S, n); Kt, s, lam = D.kernel(S)
    ref['spacings'][str(S)] = dict(depth=dep, skin=[x[0].round(6).tolist() for x in X], cells=np.round(Q[..., 0], 7).tolist(), seg=np.round(Qs, 7).tolist(), kernel_row10=np.round(Kt[10].numpy(), 8).tolist())
ref['held_b1'] = json.load(open(f'{WALK}/results/feel/tskindrum_boards.json'))['n16_b1']['drum1_S0.025']['_h']
json.dump(ref, open(f'{OUT}/drum_ref16.json', 'w'))
print('weights', os.path.getsize(f'{OUT}/drum_weights.json'), 'ref', os.path.getsize(f'{OUT}/drum_ref16.json'))
