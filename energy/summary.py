"""Tables from energy/analyze.py results: python energy/summary.py energy/results/fly_shelf.json [more files]  -> markdown on stdout.
Means over seeds and worlds per density (fly, biped) or per body x eye size (bug); "a-b" gives the range over seeds."""
import sys, json
import numpy as np
from collections import defaultdict


def key(job): return f"ns{job['ns']} N{job['N']}" if 'ns' in job else f"m{job['m']:g}"


def rng(v): v = [x for x in v if x is not None and np.isfinite(x)]; return f'{np.mean(v):.3g}' if v else '-'


def table(title, rows, cols, fn):
    groups = defaultdict(list)
    for r in rows: groups[key(r['job'])].append(r)
    out = [f'\n**{title}**\n', '| | ' + ' | '.join(cols) + ' |', '|---' * (len(cols) + 1) + '|']
    for g in sorted(groups, key=lambda s: (len(s), s)):
        out.append(f'| {g} | ' + ' | '.join(rng([fn(r, c) for r in groups[g]]) for c in cols) + ' |')
    return '\n'.join(out)


def get(d, *ks):
    for k in ks:
        if d is None or k not in d: return None
        d = d[k]
    return d


def main(files):
    for f in files:
        rows = json.load(open(f))['rows']; r0 = rows[0]; vols = list(r0['budget']); ports = [p for p in r0['ports'] if p not in ('bear', 'bear_h', 'bear_v', 'comv', 'pitch')]
        print(f'\n### {f}  ({len(rows)} runs)')
        print(table('Score', rows, list(r0['score']), lambda r, c: float(r['score'][c])))
        print(table('Energy (mean h^2) per volume', rows, vols, lambda r, c: r['budget'][c]['energy']))
        print(table('Saturated share per volume', rows, vols, lambda r, c: r['budget'][c]['saturated']))
        print(table('Silent share per volume', rows, vols, lambda r, c: r['budget'][c]['silent']))
        print(table('Port arrow length, median', rows, ports, lambda r, c: r['ports'][c]['median']))
        print(table('Spectral radius (median over visited states)', rows, vols, lambda r, c: get(r, 'spectra', c, 'rho_median')))
        print(table('Settling time tau = -1/ln rho (ticks)', rows, vols, lambda r, c: get(r, 'spectra', c, 'tau_median')))
        dc = [v for v in vols if get(r0, 'spectra', v, 'dc_gain')]
        if dc:
            print(table('DC gain, input 1 (input 2) -> output', rows, dc, lambda r, c: get(r, 'spectra', c, 'dc_gain')[0]['diag']))
            print(table('DC gain, input 2', rows, [v for v in dc if len(get(r0, 'spectra', v, 'dc_gain')) > 1], lambda r, c: get(r, 'spectra', c, 'dc_gain')[1]['diag']))
        print(table('Information from the true target (bits, best lag)', rows, list(r0['mi']), lambda r, c: r['mi'][c]['bits']))
        print(table('Transfer entropy between neighbouring ports (bits/tick)', rows, list(r0['te']), lambda r, c: r['te'][c]))
        if r0.get('join'):
            print(table('Join error: |delivered - exact sum| / |exact sum|', rows, list(r0['join']), lambda r, c: r['join'][c]['rel_err']))
            print(table('Join RMS input (arrow units)', rows, list(r0['join']), lambda r, c: r['join'][c]['rms_in']))
        srcs = list(r0['twin'])
        print(table('Twin runs: body difference peak / nudge', rows, srcs, lambda r, c: r['twin'][c]['state']['gain']))
        print(table('Twin runs: body difference half-life after its peak (ticks)', rows, srcs, lambda r, c: r['twin'][c]['state']['half_life']))
        print(table('Twin runs: body difference end / peak (> 1 grows)', rows, srcs, lambda r, c: r['twin'][c]['state']['end_over_peak']))
        tg = sorted({t for s in srcs for t in r0['twin'][s] if t not in ('state',) and t != s})
        for s in srcs:
            print(table(f'Twin runs: nudge {s} -> peak at each port / nudge', rows, [t for t in tg if t != s], lambda r, c, s=s: r['twin'][s][c]['gain']))


if __name__ == '__main__':
    main(sys.argv[1:])
