"""Collect the checks into summary.json. python frankenbolt-dents/summarize.py"""
import json
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
J = lambda n: json.loads((HERE/n).read_text())


def main():
    s = {}
    sil = J('silence.json')
    for core in ('seams', 'resistance'):
        rows = [r for r in sil if r['core'] == core]
        s['silence_'+core] = dict(dents=len(rows), flips_in_10_min=sum(r['flips_in_10_min'] for r in rows),
            max_abs_load=max(r['max_abs_load_last_5_min'] for r in rows),
            min_resistance=None if core == 'seams' else min(r['min_resistance'] for r in rows),
            max_heading_drift_deg=max(abs((r['heading_end']-r['heading_start']+180) % 360-180) for r in rows))
    li = J('lines.json')
    by = {}
    for r in li:
        by.setdefault(r['offset'], []).append(r)
    s['lines'] = {o: dict(runs=len(v), resets=[x['resets'] for x in v], theory=[x['theory_resets'] for x in v],
                          agree_any=sum((x['resets'] > 0) == (x['theory_resets'] > 0) for x in v))
                  for o, v in sorted(by.items())}
    s['lines_total'] = dict(runs=len(li), agree_any=sum((x['resets'] > 0) == (x['theory_resets'] > 0) for x in li),
                            same_line_resets=sum(x['resets'] for x in li if x['offset'] in (0, 180)),
                            same_line_runs=sum(x['offset'] in (0, 180) for x in li),
                            crossing_runs_with_resets=sum(x['resets'] > 0 for x in li if x['offset'] in (90, 270)),
                            crossing_runs=sum(x['offset'] in (90, 270) for x in li))
    res = J('resistance.json')
    rr = res['rows']
    allc = [c for r in rr for c in r['contrast_of_reset']]
    s['resistance'] = dict(L_c=res['L_c'], runs=len(rr), resets=sum(r['resets'] for r in rr),
                           min_contrast_of_a_reset=min(allc) if allc else None,
                           resets_below_floor=sum(r['set_below_floor_reset'] for r in rr),
                           runs_where_resets_equal_set_above_Lc=sum(r['resets'] == r['set_above_Lc'] for r in rr))
    fx = J('fixed.json')
    t = np.arange(600)/10
    taus = []
    for r in fx:
        g = np.array(r['gap']); ex = g-g[-1]; sel = (t > 4) & (t < 15) & (ex > 1e-3)
        taus.append(-1/np.polyfit(t[sel], np.log(ex[sel]), 1)[0])
    s['fixed'] = dict(runs=len(fx), gap_tau_s=[round(x, 2) for x in taus], floor_deg=[round(r['gap'][-1], 3) for r in fx])
    cap = J('capacity.json')
    rows = cap['rows']
    h = np.array([r['transplant'] for r in rows]); d = np.array([r['dir'] for r in rows])
    off = np.radians(h-d)
    s['capacity'] = dict(directions=360, distinct_maps=cap['distinct_maps'], theory_maps=cap['theory_maps'],
                         distinct_headings=cap['distinct_headings'], writable_seams=len(cap['writable']),
                         mean_heading_minus_push_deg=float(np.degrees(np.angle(np.exp(1j*off).mean())) % 360),
                         heading_never_steps_back=bool((np.diff(np.unwrap(np.radians(h))) >= 0).all()))
    seq = J('sequence.json')
    excess = {}
    for life in seq:
        for n, step in enumerate(life['life']):
            for j, k in enumerate(step['kept']):
                excess.setdefault(n-j, []).append(k-step['set']/107)
    s['sequence'] = dict(lives=len(seq), pushes=8,
                         kept_above_chance_by_later_pushes={a: round(float(np.mean(v)), 3) for a, v in sorted(excess.items())})
    (HERE/'summary.json').write_text(json.dumps(s, indent=1), encoding='utf8')
    print(json.dumps(s, indent=1))


main()
