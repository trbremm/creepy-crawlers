"""Summarize matched event comparisons. No scores enter development."""
import json
from .pressure_offspring import ROOT


def contrast(left, right):
    a, b = left['events'], right['events']
    return [int(test) for test in (
        a != b, a[:1] != b[:1], len(a) != len(b),
        [e[1] for e in a] != [e[1] for e in b])]


def report(data):
    native = [x for x in data if not x['clamp']]
    print('Totals: contrasts, changed events, first bud, count, attachment sequence')
    for title, pairs, indices in [
        ('strand', [('LL','CL'), ('LC','CC')], [0,1]),
        ('strand without dock', [('L0','C0')], [0,1]),
        ('equal strand', [('LL','CL'), ('LC','CC')], [2,3]),
        ('dock only', [('LL','LC'), ('CL','CC')], [0,1,2,3]),
        ('both fields', [('LL','CC')], [0,1,2,3]),
    ]:
        rows = [contrast(t['pairs'][i][a], t['pairs'][i][b])
                for t in native for i in indices for a,b in pairs]
        print(title, len(rows), *map(sum, zip(*rows)))
    for trial in data:
        print(trial['seed'], trial['stimulus'], trial['clamp'] or 'native')
        for label, row in zip(('0A','0B','1A','1B'), trial['pairs']):
            print(label, ' '.join(
                ''.join(map(str, contrast(row[a], row[b])))
                for a,b in [('LL','CC'), ('LL','CL'), ('LC','CC'), ('L0','C0'),
                            ('LL','LC'), ('CL','CC')]),
                [len(row[k]['events']) for k in ('LL','CL','LC','CC')])


if __name__ == '__main__':
    report(json.loads((ROOT / 'pressure-offspring.json').read_text()))
