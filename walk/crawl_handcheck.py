"""REVIEW 17:40 item 1: what is the best open-loop gait on 4 and on 6 legs in this simulator, with and without a cost for
resting on the belly?  python crawl_handcheck.py [samples=1500]
A gait here = one phase per leg, a duty factor d (share of the cycle a foot is down), a frequency and a sweep amplitude.
During stance the leg sweeps back at constant speed, during swing it returns; joints follow by the same velocity limits
as any controller. Random search over those numbers (plus the named gaits), 6 s episodes.
Score = forward distance - cost * seconds with the belly down, for cost in COSTS (m per second).
Writes results/handcheck.json and prints the best gait per body and cost."""
import sys, os, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import crawl
from crawl import DT, AMAX, VA, VH
COSTS = (0.0, 1.0, 2.0, 4.0)


def run(n, phase, duty, freq, amp, steps=300):
    env = crawl.Crawler(n); env.reset(); bel = 0; down = 0.0
    for t in range(steps):
        u = (freq * t * DT + phase) % 1.0; st = u < duty
        ta = np.where(st, amp * (1 - 2 * u / duty), amp * (-1 + 2 * (u - duty) / (1 - duty))); th = (~st).astype(float)
        _, _, info = env.step(np.stack([(ta - env.a) / (VA * DT), (th - env.h) / (VH * DT)], 1)); bel += info['belly']; down += env.grip().mean()
    return info['x'], abs(info['y']), bel * DT, down / steps


def main():
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 1500; rng = np.random.default_rng(0); out = {}
    for n in (4, 6):
        i = np.arange(n); pair = i // 2; named = {
            'all together, duty 0.5': (np.zeros(n), 0.5), 'pairs alternate (neighbours in antiphase), duty 0.5': (0.5 * ((pair + i % 2) % 2), 0.5),
            'one leg at a time, duty 0.75': (np.array([0, .5, .75, .25, 0, .5][:n]), 0.75), 'one leg at a time, duty 0.8': (np.array([0, .5, .75, .25, 0, .5][:n]), 0.8)}
        rows = []
        for name, (ph, d) in named.items():
            for f in (1.0, 1.5, 2.0, 3.0, 4.0):
                rows.append((name, ph, d, f, 0.8 * AMAX))
        for _ in range(N):
            rows.append(('random', rng.uniform(0, 1, n), rng.uniform(0.4, 0.9), rng.uniform(0.8, 5.0), rng.uniform(0.3, 1.0) * AMAX))
        res = [(name, ph, d, f, a) + run(n, ph, d, f, a) for name, ph, d, f, a in rows]
        print(f'\n{n} legs ({len(res)} gaits tried)')
        for c in COSTS:
            sc = [r[5] - 0.5 * r[6] - c * r[7] for r in res]; b = res[int(np.argmax(sc))]
            bestnamed = {}
            for r, s_ in zip(res, sc):
                if r[0] != 'random' and s_ > bestnamed.get(r[0], (-1e9,))[0]: bestnamed[r[0]] = (s_, r)
            print(f'  belly cost {c:.0f} m/s: best = {b[0]}: score {max(sc):5.1f}, forward {b[5]:5.1f} m, belly down {b[7]:.1f} s of 6, feet-down share {b[8]:.2f}, duty {b[2]:.2f}, {b[3]:.1f} Hz, phases {np.round(b[1], 2).tolist()}')
            for k, (s_, r) in bestnamed.items(): print(f'      {k:52s} score {s_:5.1f}  forward {r[5]:5.1f} m  belly {r[7]:.1f} s  at {r[3]:.1f} Hz')
            out[f'{n}_legs_cost{c:.0f}'] = dict(best=dict(name=b[0], score=float(max(sc)), x=float(b[5]), belly_s=float(b[7]), duty=float(b[2]), hz=float(b[3]), amp=float(b[4]), phases=np.round(b[1], 3).tolist()),
                                                named={k: dict(score=float(s_), x=float(r[5]), belly_s=float(r[7]), hz=float(r[3])) for k, (s_, r) in bestnamed.items()})
    json.dump(out, open(f'{HERE}/results/handcheck.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
