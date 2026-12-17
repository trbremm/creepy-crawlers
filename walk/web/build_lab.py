"""Refresh measurements in the current Argiope instrument through Pandora."""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
KEYS = ['c_seek', 'c_avoid', 'c_flee', 'c_listen', 'skill_orbit', 'skill_hug', 'h_seek', 'h_avoid', 'arb_v2_3']
src = open(f'{HERE}/rules.js', encoding='utf-8').read()
W = {}
for k in KEYS:
    m = re.search(r'"%s": \[([^\]]*)\]' % k, src); assert m, k
    W[k] = [round(float(v), 5) for v in m.group(1).split(',')]
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from pandora.ship import refresh_data
refresh_data("lab/index.html", {"weights": json.dumps(W, separators=(",", ":"))})
