"""Compile the binary Pandora reviewer, keep all three readings for audit."""
from pathlib import Path
import sys,json
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from pandora.catalog import catalog
from pandora.levels import levels
(root/'spawn/local/pandora-culture-001').mkdir(parents=True,exist_ok=True)
entries=catalog()
checks=[levels(entries,"check",format(i,'03b')) for i in range(8)]
rows=[c["case"] for c in checks]
for c in checks:
 for k,action in c["volume_actions"].items():
  assert action==c["case"][k]["action"]
(root/'spawn/local/pandora-culture-001/route.json').write_text(json.dumps(checks[0],indent=2))
mask=sum((checks[i]['volume_actions']['reference']=='challenge')<<i for i,row in enumerate(rows))
assert mask==60
print('Reference challenge mask',mask)
for k in ['reference','placed','shared']:
 print(k,[r[k]['action'] for r in rows])
(root/'spawn/local/pandora-culture-001/reviewer.json').write_text(json.dumps(rows,indent=2))
if len(sys.argv)>1:
 dst=Path(sys.argv[1])/'src/culture-review.js'
 dst.write_text('// Generated from Pandora levels check. Index = 4*prediction + 2*observation + distraction.\nexport const challengeMask = '+str(mask)+';\n')
