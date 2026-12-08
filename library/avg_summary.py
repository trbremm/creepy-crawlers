"""Summary of the averaged retrain (LOG 2026-12-08 16:11): per job, old shelf parts against averaged retrains, from library/results/avg_eval/*.json
and the parts' own scores.   python library/avg_summary.py  -> library/results/avg_summary.json and a table on stdout"""
import os, sys, json, glob
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lib
KEY = dict(relay='followed_12', body='followed_alone_12', invert='followed_alone_12', seek='rmse_late1', antenna='rmse_late1', mult='rmse_late1',
           nangle='cos_rmse', angle='gain_rmse', leg='walk_ratio')
HIGHER = ('relay', 'body', 'invert', 'leg')


def group(name):
    m = lib.meta(name); avg = '_avg' in name or 'dens_norm' in name
    tag = name.rsplit('_s', 1)[0]
    return m['job'], tag, avg


def main():
    rows = {}
    for fn in sorted(glob.glob(f'{HERE}/results/avg_eval/*.json')):
        r = json.load(open(fn)); name = r['part']; job, tag, avg = group(name); k = KEY[job]; S = r['settings']
        g = rows.setdefault(job, {}).setdefault(tag, dict(avg=avg, parts=[], ready=0, m1=[], m1j=[], m05=[], m2=[], m3=[], m2_sum=[], m3_sum=[]))
        g['parts'].append(name); g['ready'] += int(bool(lib.meta(name).get('ready')))
        g['m1'].append(S['m1_avg'][k]); g['m1j'].append(S['m1j_avg'][k]); g['m05'].append(S['m0.5_avg'][k]); g['m2'].append(S['m2_avg'][k]); g['m3'].append(S['m3_avg'][k])
        if 'm2_sum' in S: g['m2_sum'].append(S['m2_sum'][k]); g['m3_sum'].append(S['m3_sum'][k])
    f = lambda v: f'{min(v):.2f}-{max(v):.2f}' if v else '-'
    for job, tags in rows.items():
        print(f'== {job} ({KEY[job]}, {"higher" if job in HIGHER else "lower"} is better)')
        for tag, g in tags.items():
            print(f"  {tag:22s} ready {g['ready']}/{len(g['parts'])}  m1 {f(g['m1'])}  jitter {f(g['m1j'])}  0.5x {f(g['m05'])}  2x {f(g['m2'])}  3x {f(g['m3'])}"
                  + (f"   (summed: 2x {f(g['m2_sum'])} 3x {f(g['m3_sum'])})" if g['m2_sum'] else ''))
    json.dump(rows, open(f'{HERE}/results/avg_summary.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
