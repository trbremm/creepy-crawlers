"""Measure the gait of trained crawlers:  TAG=x python crawl_gait.py runs/a.npz runs/b.npz ...  -> prints a table, writes results/gait_<TAG>.json
For each body (4, 6, 8, 12 legs intact; 6 legs with leg 2 removed) and 5 seeds, from the grip signal of each leg over the last 2/3 of a 10 s episode:
  Hz     stepping frequency (the Fourier bin with the most power, summed over legs)
  duty   share of time a foot grips (mean over legs)
  opp    phase difference between the two legs of a pair, as a share of the cycle folded to 0..0.5 (0.5 = alternate, 0 = together)
  nbr    the same between a leg and the leg behind it on its side
  lock   how consistent those differences are across legs and seeds (1 = identical everywhere)
Controllers tied to 6 legs (sine, mlp) are measured on the 6-leg bodies only."""
import sys, os, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import crawl, crawl_es


def measure(kind, theta, L, dead=(), seeds=range(400_000, 400_005), steps=500):
    opp, nbr, hz, duty, xs = [], [], [], [], []
    for sd in seeds:
        r = crawl_es.rollout(crawl_es.make(kind, L), theta, sd, L, steps, dead=dead, record=True); xs.append(r['x'])
        G = np.array([t[3] for t in r['trace']])[steps // 3:]; live = r['env'].alive; duty.append(G[:, live].mean())
        F = np.fft.rfft(G - G.mean(0), axis=0); P = (np.abs(F) ** 2)[:, live].sum(1); P[0] = 0; k = int(P.argmax()); hz.append(k / (len(G) * crawl.DT)); ph = np.angle(F[k])
        for i in range(L):
            if not live[i] or np.abs(F[k, i]) < 1e-6: continue
            if i % 2 == 0 and live[i + 1]: opp.append(np.exp(1j * (ph[i + 1] - ph[i])))
            if i + 2 < L and live[i + 2]: nbr.append(np.exp(1j * (ph[i + 2] - ph[i])))
    f = lambda z: (abs(np.angle(np.mean(z))) / (2 * np.pi), abs(np.mean(z))) if len(z) else (np.nan, np.nan)
    (o, ol), (b, bl) = f(opp), f(nbr)
    return dict(x=float(np.mean(xs)) * 0.6, hz=float(np.mean(hz)), duty=float(np.mean(duty)), opp=float(o), opp_lock=float(ol), nbr=float(b), nbr_lock=float(bl))


if __name__ == '__main__':
    out = {}; print('| run | body | m per 6 s | Hz | duty | opp (lock) | nbr (lock) |\n|---|---|---|---|---|---|---|')
    for p in sys.argv[1:]:
        z = np.load(p, allow_pickle=True); kind = str(z['kind']); name = os.path.basename(p)[:-4]
        bodies = [(4, ()), (6, ()), (8, ()), (12, ()), (6, (2,))] if kind.startswith('leg') else [(6, ()), (6, (2,))]
        for L, dead in bodies:
            g = measure(kind, z['theta'], L, dead); b = f'{L} legs' + (', leg 2 removed' if dead else ''); out[f'{name}|{b}'] = g
            print(f"| {name} | {b} | {g['x']:.1f} | {g['hz']:.2f} | {g['duty']:.2f} | {g['opp']:.2f} ({g['opp_lock']:.2f}) | {g['nbr']:.2f} ({g['nbr_lock']:.2f}) |", flush=True)
    json.dump(out, open(f"{HERE}/results/gait_{os.environ.get('TAG', 'crawl')}.json", 'w'), indent=1)
