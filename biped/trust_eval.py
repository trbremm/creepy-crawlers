"""Which felt cue tells the growing toddler when its soles can be trusted? (biped/trust.py)

For one seed and one gate: grow the body sense from the toddler's map through sizes .25, .5, .75, 1, practising
240 T at each size (shift-lift-lower with the scaffold holding, getting up after falls), with each tick's teacher
weighted by the gate. The balance gains stay FROZEN (that seed's adult gains from growth_live_tilt), so only the
sense differs between gates. Then, at each size: the sense's error over the standing foot during the lift (both
sides, signed, in leg lengths) and recoveries on fresh worlds 900000-900007 x 2 sides (own senses, hand sums).

    python biped/trust_eval.py --seed 2 --gate gyro --out biped/results/trust_s2_gyro.json
"""
import argparse, json, time
from pathlib import Path
import numpy as np

try:
    from . import growth_sense as GS
    from .growth_support import episode
    from .growth_school import params_from
    from .trust import Gate, KINDS
except ImportError:
    import growth_sense as GS
    from growth_support import episode
    from growth_school import params_from
    from trust import Gate, KINDS

R = Path(__file__).with_name('results')


def stance_bias(W, g, p, seed, side):
    """Signed sense error over the standing foot while the other is lifted (9-13 T), scaffold driving."""
    S = GS.BodySense(len(W[0]), W)
    k = GS.SIDES.index('left' if side == 'right' else 'right')
    errs, st = [], {}

    def rec(body, tT):
        if 'b' not in st:
            S.bind(body)
            st['b'] = 1
        if 9 <= tT < 13:
            errs.append((S.predict(body) * S.L - GS.true_rel(body))[2 * k:2 * k + 2] / S.L)
    episode(g, p, seed, side, kick=3.0, record=rec, every_T=0.1)
    e = np.array(errs)
    return [round(float(x), 4) for x in e.mean(0)] if len(e) else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--seed', type=int, required=True)
    ap.add_argument('--gate', choices=KINDS, required=True)
    ap.add_argument('--practice_T', type=float, default=240.0)
    ap.add_argument('--K', type=float, default=2.0, help='trust falls off at K x the cue\'s running mean')
    ap.add_argument('--explain', choices=('head', 'com'), default=None, help='learn the teacher\'s lie with this acceleration cue (explain.py)')
    ap.add_argument('--pseed', type=int, default=8000, help='practice seed base (control: change it to see how much practice alone moves the result)')
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    s, t0 = a.seed, time.time()
    scaffold = json.loads((R / f'growth_toddler_s{s}.json').read_text())['params']
    theta = np.array(json.loads((R / f'growth_live_tilt_s{s}.json').read_text())['rows'][-1]['theta'])
    p = params_from(theta)
    W = json.loads((R / f'sense_toddler_lifts2_s{s}.json').read_text())['map']
    import trust as _T
    _T.K = a.K
    gate = Gate(a.gate)
    rows = []
    for k, g in enumerate((0.25, 0.5, 0.75, 1.0), start=1):
        if a.explain:
            try:
                from .explain import ExplainingSense
            except ImportError:
                from explain import ExplainingSense
            S = ExplainingSense(len(W[0]), W, a.explain)
        else:
            S = GS.BodySense(len(W[0]), W)
        S.P = np.eye(S.P.shape[0]) * 0.1
        S, hist, _ = GS.practice(g, a.pseed + 10 * s + k, a.practice_T, sense=S, p=scaffold, force_open=True,
                                 lifts=True, get_up=True, gate=None if a.gate == 'none' else gate)
        W = S.Wm.tolist()
        lie = np.round(S.B, 4).tolist() if a.explain else None

        def mk(body, W=W):
            X = GS.BodySense(len(W[0]), W)
            X.vel = 'lipm'
            return X.bind(body)
        rec = {side: sum(episode(g, p, w, side, kick=3.0, sense=mk, scale=2.0)['recovered']
                         for w in range(900000, 900008)) for side in GS.SIDES}
        row = {'g': g, 'falls': [h['T'] for h in hist if h.get('fallen')],
               'bias_standing_on': {('left' if side == 'right' else 'right'): stance_bias(W, g, p, 900000, side) for side in GS.SIDES},
               'recovered_by_lift': rec, 'recovered': sum(rec.values()),
               'mean_trust': round(gate.mean_trust, 3), 'lie_B': lie, 'minutes': round((time.time() - t0) / 60, 1), 'map': W}
        rows.append(row)
        print(json.dumps({k2: v for k2, v in row.items() if k2 != 'map'}), flush=True)
    Path(a.out).write_text(json.dumps({'seed': s, 'gate': a.gate, 'gains': f'growth_live_tilt_s{s}.json rows[-1]',
                                       'scaffold': f'growth_toddler_s{s}.json', 'start_map': f'sense_toddler_lifts2_s{s}.json',
                                       'practice_T': a.practice_T, 'K': a.K, 'explain': a.explain, 'pseed': a.pseed, 'test_worlds': '900000-900007', 'rows': rows}, indent=1))


if __name__ == '__main__':
    main()
