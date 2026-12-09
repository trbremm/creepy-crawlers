"""Table of the meadow boards on fresh worlds 9000-9255 (decide/evaluate.py outputs) -> decide/results/summary.md, summary.json and
docs/decide/results.js (the page's results table). Seed k of the gates stands on eye and hold seed min(k, 3); hand and blend rows are
given for that same eye seed."""
import os, json, glob
HERE = os.path.dirname(os.path.abspath(__file__)); RES = f'{HERE}/results'


def load(fn):
    p = f'{RES}/{fn}'; return json.load(open(p)) if os.path.exists(p) else []


def get(rows, m):
    r = [x for x in rows if x['m'] == m]; return r[0] if r else None


def main():
    MS = [1.0, 2.0, 3.0, 0.5]; table = []
    for k in (1, 2, 3, 4):
        e = min(k, 3)
        arms = [("today's blend", load(f'eval_blend_cal_e{e}.json')), ('hand rule', load(f'eval_hand_cal_e{e}.json')),
                ('trained gates (school)', load(f'eval_v2_s{k}.json')), ('trained gates + ES', load(f'eval_es_s{k}.json')),
                ('trained + ES, gating by shelf parts', load(f'eval_shelf8_s{k}.json'))]
        bit = load(f'eval_bit_s{k}.json')
        arms += [('hand rule, ring bit', [x for x in bit if x['arm'] == 'hand']), ('trained + ES, ring bit', [x for x in bit if x['arm'] != 'hand'])]
        for name, rows in arms:
            row = dict(seed=k, eye=e, arm=name)
            for m in MS:
                x = get(rows, m)
                if x: row[f'm{m:g}'] = dict(points=x['points'], sem=x['points_sem'], eaten=x['eaten'], caught=x['caught'], starved=x['starved'], exhausted_s=x['exhausted_s'])
            table.append(row)
    json.dump(table, open(f'{RES}/summary.json', 'w'), indent=1)
    fmt = lambda c: f"{c['points']:.2f}" if c else ''
    md = ['| seed (eye) | board | 1x | 2x | 3x | ½x | caught / starved at 1x |', '|---|---|---|---|---|---|---|']
    for r in table:
        c1 = r.get('m1')
        md.append(f"| {r['seed']} ({r['eye']}) | {r['arm']} | " + ' | '.join(fmt(r.get(f'm{m:g}')) for m in MS) + f" | {'%.2f / %.2f' % (c1['caught'], c1['starved']) if c1 else ''} |")
    open(f'{RES}/summary.md', 'w').write('Points per 120 s day (food - 5 x dead), mean of 256 fresh worlds (9000-9255; SEM about 0.3-0.4).\n\n' + '\n'.join(md) + '\n')
    html = ['<div class="scroll"><table><thead><tr><th>gate seed (eye)</th><th>board</th><th class="n">1×</th><th class="n">2×</th><th class="n">3×</th><th class="n">½×</th><th class="n">caught / starved (1×)</th></tr></thead><tbody>']
    for r in table:
        if not r.get('m1'): continue
        c1 = r['m1']; b = '<b>%s</b>' if 'ES' in r['arm'] else '%s'
        html.append(f"<tr><td>{r['seed']} ({r['eye']})</td><td>{b % r['arm']}</td>" + ''.join(f"<td class=n>{fmt(r.get(f'm{m:g}'))}</td>" for m in MS) + f"<td class=n>{c1['caught']:.2f} / {c1['starved']:.2f}</td></tr>")
    html.append('</tbody></table></div>')
    out = dict(table='\n'.join(html), honest=open(f'{HERE}/honest.html').read() if os.path.exists(f'{HERE}/honest.html') else '')
    open(os.path.join(HERE, '..', 'docs', 'decide', 'results.js'), 'w').write('window.DECIDE_RESULTS = ' + json.dumps(out) + ';\n')
    print(open(f'{RES}/summary.md').read())


if __name__ == '__main__':
    main()
