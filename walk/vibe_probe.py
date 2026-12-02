"""Look inside a vibe brain: place the predator at a bearing and distance (food straight ahead or to one side), compute the
steady foot signals (no noise), and read the brain's turn and speed. Also: how much of the turn comes from vibration vs eyes
(eyes zeroed / vibration flattened). python vibe_probe.py NAME [NAME...] -> results/vibe_probe_<NAME>.json"""
import sys, os, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import vibe


def senses(bear, dist, food_bear):
    tp = np.array([[dist * np.cos(bear), dist * np.sin(bear)]]); p = np.zeros((1, 2)); hd = np.zeros(1)
    d2 = ((vibe.FEET[None] - tp[:, None]) ** 2).sum(2); a = 1 / (1 + d2 / 4); la = np.log(a); rel = la - la.mean(1, keepdims=True); loud = a.mean(1)
    if vibe.VNORM: rel = 5 * rel; loud = np.clip(1 + np.log(loud) / 5, 0, 1)
    sm = np.array([[np.sin(food_bear), np.cos(food_bear)]]); ey = vibe._eyes(p, hd, tp); vibe.ORACLE[0] = np.array([[np.sin(bear), np.cos(bear), 1 / (1 + dist ** 2 / 25)]])
    return sm, ey, rel, np.atleast_1d(loud)


def probe(name):
    z = np.load(f'{HERE}/runs/{name}.npz'); br = vibe.make(str(z['kind'])); th = z['theta'][None]
    bears = np.radians(np.arange(-180, 181, 30)); dists = [2, 4, 6, 9, 12, 16]; out = {}
    for fb in (0.0, np.radians(60)):
        T, S, Tnoeye = np.zeros((len(dists), len(bears))), np.zeros((len(dists), len(bears))), np.zeros((len(dists), len(bears)))
        for i, d in enumerate(dists):
            for j, b in enumerate(bears):
                sm, ey, rel, loud = senses(b, d, fb); t, s, _ = br.act(th, sm, ey, rel, loud); T[i, j], S[i, j] = t[0], s[0]
                Tnoeye[i, j] = br.act(th, sm, ey * 0, rel, loud)[0][0]
        sm, ey, rel, loud = senses(0, 1e3, fb); t0, s0, _ = br.act(th, sm, ey * 0, rel * 0, np.zeros(1))
        out[f'food_{int(round(np.degrees(fb)))}'] = dict(bearings_deg=np.degrees(bears).round().tolist(), dists=dists, turn=T.round(2).tolist(), speed=S.round(2).tolist(),
                                                 turn_without_eyes=Tnoeye.round(2).tolist(), no_predator_turn=float(t0[0]), no_predator_speed=float(s0[0]))
    json.dump(out, open(f'{HERE}/results/vibe_probe_{name}.json', 'w'), indent=1)
    o = out['food_0']; print(name, 'no predator: turn', round(o['no_predator_turn'], 2), 'speed', round(o['no_predator_speed'], 2))
    print('  turn (rows: predator distance; cols: bearing -180..180 by 30; food ahead)')
    for d, r in zip(o['dists'], o['turn']): print(f'  {d:3d} m', ' '.join(f'{x:+.1f}' for x in r))
    print('  same without eyes'); [print(f'  {d:3d} m', ' '.join(f'{x:+.1f}' for x in r)) for d, r in zip(o['dists'], o['turn_without_eyes'])]
    o = out['food_60']; print('  food 60 deg left, no predator turn', round(o['no_predator_turn'], 2)); [print(f'  {d:3d} m', ' '.join(f'{x:+.1f}' for x in r)) for d, r in zip(o['dists'], o['turn'])]


if __name__ == '__main__':
    for n in sys.argv[1:]: probe(n)
