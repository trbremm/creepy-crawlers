"""Replay check: docs/volume/universe-core.js against volumes/distinction_universe.py on 88 ring cases (run from the repo root; needs node)."""
import sys, json, subprocess
sys.path.insert(0, 'volumes')
from distinction_universe import grow, ring
cases = []
for n in range(3, 14):
    for law, h in (('none', None), ('differ', None), ('novel', None), ('novel', 1), ('novel', 3), ('novel', 6), ('novel', 7), ('novel', 13)):
        u = grow(n, ring(n), law, depth_cap=80, horizon=h)
        cases.append(dict(n=n, law=law, h=h, bits=[s['history_bits'] for s in u['stats']], events=[s['events'] for s in u['stats']]))
js = """
const U=require('./docs/volume/universe-core.js');const cases=JSON.parse(require('fs').readFileSync(0,'utf8'));let bad=0;
for(const c of cases){const u=U.grow(c.n,c.law,c.h,80);const ev=u.layers.map(r=>r.filter(m=>m!==null).length);
 if(JSON.stringify(u.bits)!==JSON.stringify(c.bits)||JSON.stringify(ev)!==JSON.stringify(c.events)){bad++;console.log('MISMATCH',c.n,c.law,c.h,u.bits.slice(0,12),c.bits.slice(0,12),ev.slice(0,12),c.events.slice(0,12));}}
console.log('cases',cases.length,'mismatches',bad);"""
r = subprocess.run(['node', '-e', js], input=json.dumps(cases), capture_output=True, text=True)
print(r.stdout[-3000:], r.stderr[-2000:])
if r.returncode or 'mismatches 0' not in r.stdout:
    sys.exit(1)
