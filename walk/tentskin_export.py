"""Export real skin fields for the touch-skin page (docs/tentacle-skin/skin.json): skin seed 1, a round object (8 cm, 1.5 cm press)
pressed in at many places along the arm, read by the skin laid at 1.25, 2.5 (trained) and 5 cm. Per place and spacing: each skin cell's
arrow (x, y), x 100, and how hard its patch is pressed at the end (sum of log squeeze, x 10)."""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import tentskin as K
ZT = np.round(np.arange(0.25, 1.1501, 0.025), 4); out = dict(zt=ZT.tolist(), L=1.6, W=K.W, spacings={})
net = K.load(1)
for S in (0.0125, 0.025, 0.05):
    rng = np.random.default_rng(7); X = [K.episode(S, 0, 0.08, 0.0, z, 1, 0.015, rng) for z in ZT]; Q = K.fields(net, S, X); zc, *_ = K.cells(S)
    out['spacings'][str(S)] = dict(zc=np.round(zc, 4).tolist(), fx=np.round(100 * Q[..., 0]).astype(int).tolist(), fy=np.round(100 * Q[..., 1]).astype(int).tolist(),
                                   press=np.round(10 * np.stack(X)[:, -1].sum(-1)).astype(int).tolist())
os.makedirs(f'{HERE}/../docs/tentacle-skin', exist_ok=True)
json.dump(out, open(f'{HERE}/../docs/tentacle-skin/skin.json', 'w'), separators=(',', ':'))
print(os.path.getsize(f'{HERE}/../docs/tentacle-skin/skin.json'))
