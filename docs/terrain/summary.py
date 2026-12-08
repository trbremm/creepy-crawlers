"""Summarise the terrain arena's headless runs (docs/terrain/results/) into a markdown table for the log and results.js for the page.
   python docs/terrain/summary.py"""
import json, glob, os
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(HERE, 'results')
ARMS = [('none', 'No danger eye'), ('1', 'Danger eye, adder seed 1'), ('2', 'Danger eye, adder seed 2'), ('3', 'Danger eye, adder seed 3'), ('exact', 'Danger eye, exact adder (control)')]
V1 = [('1_v1cliff', 'v1: eye sees water and cliffs, adder 1'), ('exact_v1cliff', 'v1: water and cliffs, exact adder'), ('1_g0_v1cliff', 'v1: adder in the path, gain 0')]


def trial(tag):
    rows = []
    for w in (1, 2, 3):
        f = os.path.join(R, f'trial_w{w}_{tag}.json')
        if not os.path.exists(f): return None
        H = json.load(open(f))['history']; n = len(H)
        rows.append(dict(food=sum(h['mean'] for h in H) / n, drowned=sum(h['drowned'] for h in H) / n, cross=sum(h['cross'] for h in H) / n,
                         bridge=sum(h['bridge'] for h in H) / n, blocked=sum(h['blocked'] for h in H) / n / 24 / 3000))
    return rows


def evo(f):
    H = json.load(open(f))['history']; last = H[-10:]; first = H[:5]
    m = lambda L, k: sum(h[k] for h in L) / len(L)
    return dict(n=len(H), shore0=m(first, 'shoreShare'), shore=m(last, 'shoreShare'), seer0=m(first, 'seerShare'), seer=m(last, 'seerShare'),
                drown0=m(first, 'drowned'), drown=m(last, 'drowned'), food0=m(first, 'mean'), food=m(last, 'mean'), bridge0=m(first, 'bridge'), bridge=m(last, 'bridge'),
                wg=[h['meanWgain'] for h in last if h['meanWgain'] is not None])


md, html = [], []
md.append('| arm | food per bug (w1 / w2 / w3) | drowned of 24 per season | crossings (by bridge) | time blocked by cliffs |')
md.append('|---|---|---|---|---|')
html.append('<p class="note">The same 24 eye-ring bugs (random shelf choices, drawn once) in 3 valleys (different food and starting places), 3 seasons each, so every number rests on 9 seasons of 60 s. Food per bug; drowned bugs out of 24 per season; crossings between quarters per season, and how many of them over a bridge.</p>')
html.append('<table><thead><tr><th>Arm</th><th class="n">Food per bug</th><th class="n">Drowned / 24</th><th class="n">Crossings (by bridge)</th></tr></thead><tbody>')
for tag, name in ARMS + V1:
    rows = trial(tag)
    if not rows: continue
    avg = {k: sum(r[k] for r in rows) / 3 for k in rows[0]}
    md.append(f"| {name} | **{avg['food']:.2f}** ({' / '.join(f'{r['food']:.2f}' for r in rows)}) | **{avg['drowned']:.1f}** ({' / '.join(f'{r['drowned']:.1f}' for r in rows)}) | {avg['cross']:.1f} ({avg['bridge']:.1f}) | {100 * avg['blocked']:.0f}% |")
    if tag.endswith('v1cliff') and not html[-1].startswith('<tr class="v1">'): html.append('<tr><td colspan="4" class="note">First version, before the change: the eye also saw cliffs</td></tr>')
    html.append(f"<tr{' class=\"v1\"' if 'v1' in tag else ''}><td>{name}</td><td class=\"n\">{avg['food']:.2f}</td><td class=\"n\"><b>{avg['drowned']:.1f}</b></td><td class=\"n\">{avg['cross']:.1f} ({avg['bridge']:.1f})</td></tr>")
html.append('</tbody></table>')

def done(f):
    try: json.load(open(f)); return True
    except Exception: return False
ev = [f for f in sorted(glob.glob(os.path.join(R, 'evo', 'evo_s*.json'))) if done(f)]; evn = [f for f in sorted(glob.glob(os.path.join(R, 'evo', 'evo_noshore_s*.json'))) if done(f)]
if ev:
    md.append(''); md.append('| run | gens | danger eye share (gens 0-4 → last 10) | eye ring share | drowned / 24 | food per bug | bridge crossings | gain (last 10) |'); md.append('|---|---|---|---|---|---|---|---|')
    html.append('<h3>Evolution</h3><p class="note">Full arena genome plus the danger-eye slot; a quarter of generation 0 carry one. Averages over generations 0-4 and over the last 10.</p>')
    html.append('<table><thead><tr><th>Run</th><th class="n">Danger eye share</th><th class="n">Drowned / 24</th><th class="n">Food per bug</th></tr></thead><tbody>')
    for f in ev + evn:
        e = evo(f); name = os.path.basename(f)[4:-5]
        wg = f"{min(e['wg']):.2f}-{max(e['wg']):.2f}" if e['wg'] else '-'
        md.append(f"| {name} | {e['n']} | {100 * e['shore0']:.0f}% → **{100 * e['shore']:.0f}%** | {100 * e['seer0']:.0f}% → {100 * e['seer']:.0f}% | {e['drown0']:.1f} → **{e['drown']:.1f}** | {e['food0']:.2f} → {e['food']:.2f} | {e['bridge0']:.1f} → {e['bridge']:.1f} | {wg} |")
        html.append(f"<tr><td>{'seed ' + name[1:] if name.startswith('s') else 'no danger eye allowed, seed ' + name.split('_s')[-1]}</td><td class=\"n\">{100 * e['shore0']:.0f}% → <b>{100 * e['shore']:.0f}%</b></td><td class=\"n\">{e['drown0']:.1f} → <b>{e['drown']:.1f}</b></td><td class=\"n\">{e['food0']:.2f} → {e['food']:.2f}</td></tr>")
    html.append('</tbody></table>')
extra = os.path.join(HERE, 'results_note.html')
if os.path.exists(extra): html.append(open(extra, encoding='utf-8').read())
print('\n'.join(md))
with open(os.path.join(HERE, 'results.js'), 'w', encoding='utf-8') as fh:
    fh.write('// GENERATED by docs/terrain/summary.py from docs/terrain/results/: do not edit by hand.\nwindow.TERRAIN_RESULTS = ' + json.dumps({'html': '\n'.join(html)}) + ';\n')
