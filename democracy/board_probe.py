"""Exercise the inherited bids through the original compiler, with no council optimizer."""
import json
from pathlib import Path
import subprocess
import sys
from .council import BASE, collect, verify

HERE = Path(__file__).parent


def splits(n):
    if not n:
        yield []
    for first in range(1, n+1):
        for rest in splits(n-first):
            yield [first, *rest]


def main():
    revised = '--revised' in sys.argv
    frozen = json.loads((HERE/('revised.json' if revised else 'allele.json')).read_text(encoding='utf8'))
    assert json.loads(subprocess.check_output(['node', HERE/'selection.cjs', 'select',
                                             'revised' if revised else 'first'])) == frozen
    g = frozen['locus']
    needs = collect()
    boards = [dict(id=n.member, parts=sorted(n.requires-BASE), drive=4 if n.member=='curiosity' else 1)
              for n in needs]
    jobs = {}
    for mode, gene in [('full',g), ('silent',dict(g,drive=0)), ('alone',dict(g,neighbors=0)),
                       ('no_wait',dict(g,delay=0)), ('no_shortfall',dict(g,shortfall=0))]:
        for grants in splits(5):
            jobs[mode,tuple(grants)] = dict(g=gene,requests=boards,grants=grants,prices={'report':2})
        jobs[mode,'repeat'] = dict(g=gene,requests=[dict(b,drive=1) for b in boards
                                    if b['id'] in ('curiosity','play')],
                                    grants=[1]*10,prices={'report':2},renew=True)
    if revised:
        for grants in splits(5):
            renamed = [dict(b,id='zz' if b['id']=='curiosity' else b['id']) for b in boards]
            jobs['renamed',tuple(grants)] = dict(g=g,requests=renamed,grants=grants,prices={'report':2})
        jobs['cancel', (4,1)] = dict(g=g,requests=[dict(b,until=1) if b['id']=='curiosity' else b
                                                 for b in boards],grants=[4,1],prices={'report':2})
    traces = json.loads(subprocess.check_output(['node', HERE/'selection.cjs'],
                        input=json.dumps(list(jobs.values())).encode()))
    cache, results = {}, {}
    for (mode, key), trace in zip(jobs, traces, strict=True):
        row = results.setdefault(mode,dict(completed=0,misses=[]))
        for tick in trace:
            owned = BASE.union(tick['owned'])
            if owned not in cache:
                cache[owned] = verify(owned,[n.member for n in needs])
            tick['compiled'] = cache[owned]
        if key == 'repeat':
            row['repeat'] = next((i for i,t in enumerate(trace,1) if 'curiosity' in t['compiled']),None)
            row['plays'] = sum('play' in t['buy'] for t in trace)
            if mode=='full':
                row['history'] = trace
        else:
            assert sum(2 if p=='report' else 1 for p in trace[-1]['owned'])+trace[-1]['cash']==5
            if 'curiosity' in trace[-1]['compiled']:
                row['completed'] += 1
            else:
                row['misses'].append(key)
                row.setdefault('first',trace)
            if key == (4,1):
                row['split'] = trace
    if revised:
        assert results['renamed']['completed']==results['full']['completed']==16
        assert results['full']['repeat'] and results['no_wait']['repeat'] is None
        assert results['cancel']['split'][1]['buy'] and not results['cancel']['completed']
    print(json.dumps(results,indent=2))


if __name__ == '__main__':
    main()
