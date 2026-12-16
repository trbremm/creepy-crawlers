"""Additional crossover. Exchange the two inherited cards before fresh childhoods."""
import json
import sys
from pathlib import Path
import numpy as np
import torch
from .tips import trial, save


def audit(folder):
    torch.set_num_threads(1)
    pairs = []
    for seed in range(1701, 1713):
        data = json.loads((folder/f'{seed}.json').read_bytes())
        p, c = data['parent'], data['child']
        _, exchanged = trial(seed, p['cards'][::-1])
        assert exchanged['outcomes']['silent'] == c['outcomes']['silent']
        events = p['events']
        first = []
        for i in [0, 1]:
            ticks = [t for t, j, *_ in events if i == j]
            first.append([a for t, j, a, *_ in events if j == i and t == min(ticks)])
        pairs.append(dict(seed=seed, first=first, exchanged=exchanged['outcomes']['inherited'],
            timing=[next((t for t,j,*_ in events if j == i), None) for i in [0,1]],
            extensions=[len(a)-1 for arms in p['arms'][:2] for a in arms],
            quiet=sum(len(a)-1 for arms in p['arms'][4:6] for a in arms),
            loops=[len(s) for s in p['seams'][:2]],
            changed=p['arms'][0]!=p['arms'][1],
            rna_changes=sum(p['arms'][i]!=p['arms'][8+i] for i in [0,1]),
            loop_changes=sum(p['arms'][i]!=p['arms'][10+i] for i in [0,1]),
            parent={m:v['mm'] for m,v in p['summary'].items()},
            child={m:v['mm'] for m,v in c['summary'].items()} |
                  dict(exchanged=exchanged['summary']['inherited']['mm'])))
    save(folder/'audit.json', pairs)
    for group, base in [('parent','live'), ('child','inherited')]:
        for m in pairs[0][group]:
            v = np.array([p[group][m] for p in pairs])
            d = np.array([p[group][base] for p in pairs])-v
            print(group, m, v.mean(), d.mean(), (d>0).sum(), d.min(), d.max())
    for k in ('quiet','changed','rna_changes','loop_changes','extensions','loops'):
        print(k, np.sum([p[k] for p in pairs], axis=0))
    print('first', [x for p in pairs for x in p['first']])


if __name__ == '__main__':
    audit(Path(sys.argv[1]))

