"""Run matched drive, gap and direct switches without restarting the volume."""
from copy import copy
import argparse
import json
import torch
from .inherited_skill import anatomy, Unary, births, inputs, readout
from volumes.reversible_buds import Reversible
from volumes.somatic_buds import Growing

PATHS = ('gap', 'steady', 'switch')


def probe(h):
    # The legacy reader cold-starts wave buffers on shallow copies. Isolate
    # the new age counter too, and freeze topology for every challenge.
    z = copy(h)
    if isinstance(z, Reversible):
        z.floor = 0.
        z.quiet = torch.zeros_like(h.quiet)
    return readout(z, True)


def run(seed, floor, patience, reversible, gate=True, protect=True, gap_gain=0.):
    K, F, _, _ = anatomy()
    c = Unary(F)
    length, bend = births(c)
    host = Reversible if reversible else Growing
    opts = dict(protect=protect, gate=gate, floor=floor, patience=patience) if reversible else {}
    h = host(c, K, F, seed, length[:4, 0].repeat(3, 0), bend[:4, 0].repeat(3, 0),
             ['both']*12, **opts)
    dose = torch.full((h.B,), .1)
    timeline, samples = [], {}
    for block, raw in enumerate(inputs(8101, 24, False)):
        x = torch.tensor(raw, dtype=torch.float32)
        force = x.norm(dim=1) * x[:, 0].sign()
        directions = torch.tensor([[1.,0.]]*3 if block < 8 else
                                  [[gap_gain,0.],[1.,0.],[0.,1.]] if block < 16 else
                                  [[0.,1.],[1.,0.],[0.,1.]])
        for amplitude in force:
            h.wave(amplitude * directions.repeat(4, 1))
            h.breathe()
            h.learn(dose)
        retired = h.retired if reversible else torch.zeros_like(h.count)
        timeline.append(dict(t=h.t, active=h.count.tolist(), retired=retired.tolist(),
                             denied=h.denied.tolist()))
        if block in (3, 7, 15, 23):
            samples[h.t] = dict(rms=probe(h).tolist(), strand=h.lengths.tolist(),
                                born=h.when.tolist())
    return dict(seed=seed, reversible=reversible, timeline=timeline, samples=samples)


def summarize(data):
    for trial in data['runs']:
        print(trial['seed'], 'live' if trial['reversible'] else 'original')
        for frame in trial['timeline'][7::8]:
            def totals(key):
                return [sum(frame[key][j::3]) for j in range(3)]
            print(frame['t'], totals('active'), totals('retired'), totals('denied'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, epilog=(
        'Columns are totals over four founders: A-gap-B, A-A-A, A-B-B. '
        'Each row shows tick, active buds, cumulative retirements and denied births.'))
    parser.add_argument('--floor', type=float, default=.0004)
    parser.add_argument('--patience', type=int, default=96)
    parser.add_argument('--gap-gain', type=float, default=0., help='fraction of input A during the gap')
    parser.add_argument('--seeds', type=int, nargs='+', default=[4050,4051,4052])
    parser.add_argument('--retract-only', action='store_true')
    parser.add_argument('--allow-fading', action='store_true')
    parser.add_argument('--live-only', action='store_true')
    parser.add_argument('--json', action='store_true')
    args = parser.parse_args()
    torch.set_num_threads(1)
    with torch.no_grad():
        data = dict(paths=PATHS, gap_gain=args.gap_gain, floor=args.floor, patience=args.patience,
                    gate=not args.retract_only, protect=not (args.allow_fading or args.retract_only),
                    runs=[run(s, args.floor, args.patience, opt, not args.retract_only,
                              not (args.allow_fading or args.retract_only), args.gap_gain)
                          for s in args.seeds for opt in ([True] if args.live_only else (False, True))])
    if args.json:
        print(json.dumps(data, allow_nan=False))
    else:
        summarize(data)
