"""Additional probes after freezing the school. Score occurrence IDs, then drawings."""
import argparse
import json
from pathlib import Path
from .escher_binding import HOME, SEEDS, panel, score, dump


def fronted():
    targets = dict(panel()[2][0][1])
    for lead in ('near','beside'):
        for roles in [('eyes','wings'),('wings','eyes')]:
            for marks in [('sparkling','circular'),('circular','sparkling')]:
                a,b = roles
                x,y = marks
                text = (f'Draw a bird. {lead.capitalize()} the {b}, make the {a} {x} '
                        f'and {lead} the {a}, make the {b} {y}.')
                p = dict(zip(roles,marks))
                yield dict(name=lead,text=text,links=[(9,8),(17,16)],
                           expected=targets[f"Draw a bird with {p['eyes']} eyes and {p['wings']} wings."])


def run(folder):
    rows = list(fronted())
    results = []
    for seed in SEEDS:
        model = json.loads((folder/f'{seed}.json').read_bytes())
        for mode in ('learned','nearest','adjacent'):
            result,groups = score(rows,model,mode)
            for row,group in zip(rows,groups):
                assert set(row['links']) <= {(e['i'],e['j']) for e in group}
            print(seed,mode,result['totals'],flush=True)
            results.append(dict(seed=seed,mode=mode,**result))
    dump(folder/'fronted.json',dict(exam=rows,results=results))


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--folder',type=Path,default=HOME/'binding')
    run(parser.parse_args().folder)
