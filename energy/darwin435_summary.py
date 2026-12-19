import json
from pathlib import Path
rows=json.loads(Path('energy/results/darwin435.json').read_bytes())['rows']
for p in ('s1','s2','s3',''):
 group=[r for r in rows if r['part'].endswith(p)]
 print(p or 'all')
 for k in ('0.05','0.1','0.25','6.0'):
  s={v:sum(r['pairs'][k][v] for r in group) for v in group[0]['pairs'][k]}
  print(k,s,round(s['difference']/s['n'],4))
 for k in ('position','strength'):
  s={v:sum(r['half'][k][v] for r in group) for v in group[0]['half'][k]}
  print(k,s,round((s['keep']-s['reverse'])*1000/s['weight'],4),sum(r['half'][k]['keep']>r['half'][k]['reverse'] for r in group))
 print('coverage',sum(r['pairs']['0.1']['half']>0 for r in group))
