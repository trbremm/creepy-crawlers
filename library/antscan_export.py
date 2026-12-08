"""Days for the antennae page (docs/antennae/): the same wood-pile worlds walked by the same bug with no antenna, the shelf antenna (v3, fixed
feelers) and the scanning board (hold + commit + override). Recorded by library/antscan.py day_wood(track=True); every 4th tick kept.
  DECAY=0.97 python library/antscan_export.py [world seeds...]   -> docs/antennae/days.json"""
import os, sys, json
os.environ.setdefault('DECAY', '0.97')
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import antscan as AS, compose as CP

ARMS = [('none', 'No antenna'), ('v3s1', 'Shelf antenna (fixed feelers)'), ('board:hand:override_avg_s1:hold=hold_d97_avg_s1', 'Scanning antennae (board)')]


def main():
    worlds = [int(w) for w in sys.argv[1:]] or [900001, 900003, 900005]
    AR = AS._libarena(); rng = np.random.default_rng(1000 * 4 + 0); spec = CP.random_spec(4, rng, AR.pools('C', rng), AR.PIECE, AR.CLOCK_N)
    out = dict(source='library/antscan_export.py (stage C bug, mix 0 of the final runs; fresh worlds)', dt=0.02 * 4, flen=AS.FLEN, worlds=[])
    for w in worlds:
        W = dict(seed=w, arms=[])
        for arm, label in ARMS:
            r = AS.day_wood(CP.Brain(spec), 4, w, arm, track=True); fr = r['path'][::2]
            W['posts'] = [[round(v, 2) for v in p] for p in r['posts']]
            ev = [[i // 2, [[round(a, 2), round(b, 2)] for a, b in f]] for i, f in r['food_events']]
            W['arms'].append(dict(arm=arm, label=label, eaten=r['eaten'], stuck=round(r['stuck'], 3), food0=[[round(a, 2), round(b, 2)] for a, b in r['food0']], food_events=ev,
                                  f=[[round(p[0], 2), round(p[1], 2), round(p[2], 3), [round(v, 2) for v in p[3]], [round(v, 2) for v in p[4]], round(p[5], 2),
                                      [[round(a, 2), round(b, 2)] for a, b in p[6]], p[7], round(p[8], 2)] for p in fr]))
            print(w, label, r['eaten'], round(r['stuck'], 2), flush=True)
        out['worlds'].append(W)
    path = os.path.join(HERE, '..', 'docs', 'antennae', 'days.json'); os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump(out, open(path, 'w'), separators=(',', ':')); print('wrote', path, os.path.getsize(path))


if __name__ == '__main__':
    main()
