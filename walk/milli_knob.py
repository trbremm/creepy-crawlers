"""Probe, no training: a 'wave length' knob. Take trained millipede weights, overwrite the same-side coupling offsets of
the leg rule so that the rear neighbour leads the front one by 2*pi/k (k = wave length in segments), and measure what
the volume does with it.  python milli_knob.py runs/milli_<kind>_<seed>.npz [segments]  -> results/milli_knob_<name>.json
Optional env STRENGTH: also set the same-side coupling strengths to this value (default: keep the trained ones)."""
import sys, os, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import milli_es


def knob(theta, k, strength=None):
    th = theta.copy(); d = 2 * np.pi / k if k else 0.0
    th[10], th[11] = -d, d                                                  # cpsi: [opposite, leg in front, leg behind]
    if strength is not None: th[7] = th[8] = strength
    return th


if __name__ == '__main__':
    p = sys.argv[1]; ns = int(sys.argv[2]) if len(sys.argv) > 2 else 10; z = np.load(p, allow_pickle=True)
    st = os.environ.get('STRENGTH'); st = float(st) if st else None; out = {}
    for k in (2, 3, 4, 6, 8, 12, -6, -4):
        r = [milli_es.rollout(knob(z['theta'], k, st), s, ns, 300, stiff=bool(z['stiff']), stats=True) for s in range(200_000, 200_010)]
        lag = float(np.angle(np.mean(np.exp(1j * np.array([q['lag'] for q in r])))))
        out[k] = dict(x=float(np.mean([q['x'] for q in r])), belly=float(np.mean([q['belly'] for q in r])), lag=lag, target=2 * np.pi / k,
                      coherence=float(np.mean([q['coherence'] for q in r])), duty=float(np.mean([q['duty'] for q in r])), n=len(r))
        print(f"k {k:3d} (target lag {2*np.pi/k:+.2f})  forward {out[k]['x']:5.1f} m  belly {out[k]['belly']:4.0%}  lag {lag:+.2f}  coherence {out[k]['coherence']:.2f}", flush=True)
    name = os.path.basename(p)[:-4] + (f'_S{ns}' if ns != 10 else '') + (f'_str{st}' if st is not None else '')
    json.dump(dict(src=p, nseg=ns, strength=st, knob=out), open(f'{HERE}/results/milli_knob_{name}.json', 'w'), indent=1)
