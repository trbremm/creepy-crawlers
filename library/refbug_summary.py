"""Summary of the reference bug runs (library/refbug.py, refscan.py; thread "Retrofit the critters bug as reference", 2026-12-12).
  python library/refbug_summary.py   -> prints the tables, writes library/results/refbug/summary.txt"""
import os, json, glob
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); D = f'{HERE}/results/refbug'
DS = ['e', '0.5', '1', '2', '3']


def table(rows, title):
    out = [title, f'{"arm":18s} ' + ' '.join(f'{("d" + d):>14s}' for d in DS)]
    for arm in dict.fromkeys(r['arm'] for r in rows):
        cells = []
        for d in DS:
            e = [r['eaten'] for r in rows if r['arm'] == arm and r['dens'] == d]
            cells.append(f'{np.mean(e):6.2f} (n {len(e):3d})' if e else f'{"-":>14s}')
        out.append(f'{arm:18s} ' + ' '.join(f'{c:>14s}' for c in cells))
    return out


def main():
    lines = []
    swaps = [r for f in sorted(glob.glob(f'{D}/swaps_*.json')) for r in json.load(open(f))]
    for bug in 'ABC':
        lines += table([r for r in swaps if r['bug'] == bug], f'\nWhole bug {bug} (bend, two eyes, food in 60 s; de = exact 1x, others jittered clouds): food per world')
    keep = [r for f in sorted(glob.glob(f'{D}/keepleg_*.json')) for r in json.load(open(f))]
    if keep:
        for bug in 'ABC':
            lines += table([r for r in keep if r['bug'] == bug], f'\nControl, bug {bug}: legs held at exact 1x, the rest at density m')
    sc = f'{D}/scan_s123.json'
    if os.path.exists(sc):
        r = json.load(open(sc)); lines.append('\nScan antennae inside bug A (wood world, only the scan parts at density m): food, stuck share')
        lines.append(f'none: food {np.mean([x["eaten"] for x in r if x["arm"] == "none"]):.2f} stuck {np.mean([x["stuck"] for x in r if x["arm"] == "none"]):.3f}')
        for d in DS:
            a = {(x['arm'][-1], x['world']): x for x in r if x['dens'] == d and x['arm'].startswith('avg')}
            f = {(x['arm'][-1], x['world']): x for x in r if x['dens'] == d and x['arm'].startswith('field')}
            dd = np.array([f[k]['eaten'] - a[k]['eaten'] for k in a]); se = dd.std(ddof=1) / np.sqrt(len(dd))
            lines.append(f'd{d:4s} avg {np.mean([x["eaten"] for x in a.values()]):5.2f} stuck {np.mean([x["stuck"] for x in a.values()]):.3f} | field {np.mean([x["eaten"] for x in f.values()]):5.2f} '
                         f'stuck {np.mean([x["stuck"] for x in f.values()]):.3f} | field - avg {dd.mean():+.2f}, 95% {dd.mean() - 1.96 * se:+.2f}..{dd.mean() + 1.96 * se:+.2f} (n {len(dd)} paired)')
    txt = '\n'.join(lines); print(txt); open(f'{D}/summary.txt', 'w').write(txt.strip() + '\n')


if __name__ == '__main__':
    main()
