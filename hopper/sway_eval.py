"""Isolated test of the ring sway (hopper/peer.py RingSway, log 2026-12-13): the frozen range parts (range_avg_v3_s<k> on eye
chi_mirpair_s<k>) read the parallax of fresh scenes peered with the hand sine sway and seam, and with the ring's sway and seam, on the
same leaves (distance 2-10 m, bearing offset +-0.1, eye settled 20-200 ticks first, drawn per 128 scenes).
Range seeds 1 and 3 only: range_avg_v3_s2 does not read the parallax (1.95 m at 1x, constant), and eye chi_mirpair_s4 is not in the repo. Upstream parts, ring and range part at density m.
  KS=1,3 MS=1,2,3,0.5 NB=1024 python hopper/sway_eval.py [scan]   -> hopper/results/sway_eval<TAG>.json
  scan: KSEAM 2-6 x NRING 10, 11, then GSW at 10/4, at 1x on range seed 1 (picks the geometry constants; the test proper uses other scenes)
Score: |range error| (m) of the mean of the last 6 brain ticks of 60: median and 90th percentile (the range part's bar: .6 / 1.5)."""
import os, sys, json, time
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault('THREADS', '1')
import peer as P, range_school as RS
sys.path.insert(0, os.path.join(HERE, '..', 'library')); import lib
T = 60


@torch.no_grad()
def errors(k, m, arm, nb, seed, n=None, kseam=None):
    out = []
    for b0 in range(0, nb, 128):           # a new settling length and upstream draw per 128 scenes (one pre for all scenes correlates them)
        B = min(128, nb - b0); srng = np.random.default_rng([seed, k, int(10 * m), b0]); pre = int(srng.integers(20, 201))
        if arm == 'sine':
            x, d = P.scenes(B, srng, T, off=0.1, pre=pre); seams = None
        else:
            rs = P.RingSway(B, m, np.random.default_rng([seed, k, int(10 * m), b0, 7]), n=n, kseam=kseam); u, seams = rs.trace(T)
            x, d = P.scenes(B, srng, T, off=0.1, pre=pre, lat_eye=P.ring_lat(u, T * P.SUBP))
        D = P.parallax(k, torch.tensor(x), m, np.random.default_rng([seed, k, b0]), pre=pre, seams=seams).T.contiguous()
        o = RS.run(lib.load(f'range_avg_v3_s{k}'), D, m, np.random.default_rng(int(10 * m) + 7)).numpy()
        out.append(P.uncode(o[:, -6:].mean(1)) - d)
    e = np.concatenate(out); a = np.abs(e); return dict(med=round(float(np.median(a)), 3), p90=round(float(np.percentile(a, 90)), 3), bias=round(float(np.median(e)), 3))


def main():
    t0 = time.time(); tag = os.environ.get('TAG', '')
    if sys.argv[1:] == ['scan']:
        rows = []
        for n in (10, 11):
            for ks in range(2, 7):
                r = errors(1, 1.0, 'ring', 256, 99, n, ks); r.update(n=n, kseam=ks); rows.append(r); print(json.dumps(r), f'{time.time() - t0:.0f}s', flush=True)
        for g in (1.0, 1.15, 1.45, 1.6):
            P.GSW = g; r = errors(1, 1.0, 'ring', 256, 99, 10, 4); r.update(n=10, kseam=4, gsw=g); rows.append(r); print(json.dumps(r), flush=True)
        P.GSW = 1.45; r = errors(1, 1.0, 'sine', 256, 99); r.update(arm='sine'); rows.append(r); print(json.dumps(r), flush=True)
        json.dump(rows, open(f'{HERE}/results/sway_scan{tag}.json', 'w'), indent=1); return
    KS = [int(x) for x in os.environ.get('KS', '1,3').split(',')]; MS = [float(x) for x in os.environ.get('MS', '1,2,3,0.5').split(',')]
    NB = int(os.environ.get('NB', '1024')); rows = []
    for k in KS:
        for m in MS:
            for arm in ('sine', 'ring'):
                r = errors(k, m, arm, NB, 1); r.update(k=k, m=m, arm=arm, n=P.NRING, kseam=P.KSEAM); rows.append(r); print(json.dumps(r), f'{time.time() - t0:.0f}s', flush=True)
    json.dump(rows, open(f'{HERE}/results/sway_eval{tag}.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
