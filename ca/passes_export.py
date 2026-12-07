"""Collect the clusterpass runs for the viewer page docs/volume/passes.html.   python passes_export.py  -> docs/volume/passes_data.js
Per run: the snapshots clusterpass.py saved (start, before and after every pass, end): positions, speaking strengths, cluster of every neuron,
error on soup; plus the error curve."""
import json, glob, os
HERE = os.path.dirname(os.path.abspath(__file__)); out = []
NAME = dict(none='No passes (positions stay as scattered)', cluster='Clustering passes (like moves towards like)', random='Random moves of the same size', shuffle='Pull random groups together', posgrad='Positions learned by gradient')
for arm in ('cluster', 'shuffle', 'random', 'none', 'posgrad'):
    for f in sorted(glob.glob(f'{HERE}/results/clusterpass_{arm}_[0-9]*.json')):
        d = json.load(open(f)); out.append(dict(id=f"{arm}_{d['seed']}", title=f"{NAME[arm]}, seed {d['seed']}", final=d['score']['act']['soup'], curve=d['curve'],
                                                 frames=[dict(step=h['step'], note=h['note'], pos=h['pos'], speak=h['speak'], clusters=h['clusters'], err=h['soup_act']) for h in d['history']]))
open(f'{HERE}/../docs/volume/passes_data.js', 'w').write('window.PASSES = ' + json.dumps(out, separators=(',', ':')) + ';\n'); print(len(out), 'runs:', ' '.join(o['id'] for o in out))
