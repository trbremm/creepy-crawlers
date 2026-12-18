"""Leave one transition entirely unpractised, including negative practice."""
import argparse
import json
from pathlib import Path
from .escher_clauses import (HOME, SEEDS, fixtures, curriculum, chomsky, worker,
                             parse, dump)


def cells(depth):
    return {(s,t) for _,trace in fixtures(range(depth+1),True) for s,t,_ in trace}


def run(folder):
    missing = cells(2)-cells(1)
    assert missing=={(11,6)}
    rows = json.loads((folder/'cases.json').read_bytes())[0]
    prompts = [r['text'] for r in rows]
    report = []
    for seed in SEEDS:
        gene = chomsky.write(seed)
        board = chomsky.grow(gene)
        sequence = curriculum(seed,False)
        rest = [item for item in sequence if item[:2] not in missing]
        omitted = [item for item in sequence if item[:2] in missing]
        cold, = worker(board,[dict(lessons=rest)])
        warm, = worker(board,[dict(saved=cold['state'],lessons=omitted)])
        for label,pupil in [('missing',cold),('returned',warm)]:
            runs = parse(gene,pupil['state'],prompts)
            counts = {}
            failures = []
            for row,r in zip(rows,runs,strict=True):
                key = row['depth']
                counts.setdefault(key,0)
                if r['ok'] and r['links']==row['links']:
                    counts[key]+=1
                else:
                    failures.append(r['steps'][-1])
            report.append(dict(seed=seed,arm=label,counts=counts,last=failures))
            print(seed,label,counts,flush=True)
    dump(folder/'omission.json',report)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--folder',type=Path,default=HOME/'clauses')
    run(parser.parse_args().folder)
