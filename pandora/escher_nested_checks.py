"""Independent, asymmetric occurrence probes for a frozen Escher reader."""
import argparse
import json
from pathlib import Path
import random

from .escher_clauses import HOME, SEEDS, evaluate, parse, dump
from .escher_variation import relative


def asymmetric():
    rng = random.Random(1601)
    for left,right in [(0,4),(3,1),(2,7),(8,3),(10,0),(1,11)]:
        for reverse in (False,True):
            for first in ('circular','sparkling'):
                for second in ('circular','sparkling'):
                    text,links = [],[]
                    def clause(part,mark,remaining,visible):
                        start = len(text)
                        text.extend([part,'that'])
                        if remaining:
                            text.extend(['unlike','the'])
                            other = 'sparkling' if mark=='circular' else 'circular'
                            clause(rng.choice(['eyes','wings']),other,remaining-1,False)
                        text.append('are')
                        links.append([start,len(text),visible])
                        text.append(mark)
                    text.extend(['unlike','the'])
                    clause(rng.choice(['eyes','wings']),rng.choice(['circular','sparkling']),1,False)
                    text.extend(['draw','a','bird','with'])
                    clause('wings' if reverse else 'eyes', first,left,True)
                    text.append('and')
                    clause('eyes' if reverse else 'wings', second,right,True)
                    yield dict(text=' '.join(text).capitalize()+'.',links=links,
                               depth=max(left,right),lengths=[left,right])


def challenge(folder):
    rows = list(asymmetric())
    original = [row for row in relative() if row['name']=='relative']
    broken = ['Draw a bird with eyes that are circular and wings that are.',
              'Draw a bird with eyes that unlike the wings that are circular.',
              'Draw a bird with eyes that are are circular and wings that are sparkling.',
              'Draw a bird with eyes that are blue and wings that are sparkling.']
    report = []
    for seed in SEEDS:
        model = json.loads((folder/f'{seed}.json').read_bytes())
        organ = model['clauses']
        totals,runs,outputs = evaluate(model,rows)
        replay = parse(organ['gene'],organ['state'],[r['text'] for r in original])
        from .escher_requests import read
        commands = read(model,[r['text'] for r in original])
        assert all(r['ok'] and [(m,n) for n,m,_ in r['links']]==row['links'] and p==row['expected']
                   for r,row,p in zip(replay,original,commands,strict=True))
        assert not any(read(model,broken))
        assert all(r['ok'] and r['links']==row['links'] for r,row in zip(runs,rows))
        print(seed,totals,flush=True)
        report.append(dict(seed=seed,totals=totals,original=commands,outputs=outputs,
                           returned=[r['links'] for r in runs]))
    dump(folder/'asymmetric.json',dict(rows=rows,original=original,broken=broken,report=report))


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--folder',type=Path,default=HOME/'clauses')
    challenge(parser.parse_args().folder)
