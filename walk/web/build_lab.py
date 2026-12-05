"""Build docs/lab/index.html ("Make your own brain") from lab_page.html, inlining the trained weights it needs from rules.js.
  cd walk/web && python build_lab.py
Weights: c_seek, c_avoid, c_flee, c_listen (creature skill brains), skill_orbit, skill_hug (skill school), h_seek, h_avoid (two halves + link),
arb_v2_3 (learned chooser). Same numbers as the critters page."""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
KEYS = ['c_seek', 'c_avoid', 'c_flee', 'c_listen', 'skill_orbit', 'skill_hug', 'h_seek', 'h_avoid', 'arb_v2_3']
src = open(f'{HERE}/rules.js', encoding='utf-8').read()
W = {}
for k in KEYS:
    m = re.search(r'"%s": \[([^\]]*)\]' % k, src); assert m, k
    W[k] = [round(float(v), 5) for v in m.group(1).split(',')]
page = open(f'{HERE}/lab_page.html', encoding='utf-8').read().replace('/*WEIGHTS*/null', json.dumps(W, separators=(',', ':')))
out = os.path.join(HERE, '..', '..', 'docs', 'lab'); os.makedirs(out, exist_ok=True)
open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(page)
print('wrote docs/lab/index.html', {k: len(v) for k, v in W.items()})
