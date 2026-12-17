"""Read the preserved #611 observations without running a brain."""
from statistics import mean, median
from .spark_boundary import HOME, load


def report(rows):
    for room in ('all', 'corner', 'open', 'lower', 'upper', 'side'):
        cases = [r for r in rows if room in ('all', r['arena']) or
                 (room == 'corner' and r['arena'] != 'open')]
        old = [r for r in cases if 'events' in r]
        fresh = [r for r in cases if 'departure' in r]
        events = [e for r in old for e in r['events']]
        print(room, 'crossings', len(events), 'writes', sum(r['arrival']['writes'] for r in old))
        for label, group in [
            ('all', events),
            ('sensed reverse', [e for e in events if e['along'] < 0]),
            ('true reverse', [e for e in events if e['trueAlong'] < 0]),
            ('backward step', [e for e in events if e['forward'] < 0]),
            ('success', [e for e in events if e['forward'] >= .0004 and e['trueAlong'] > 0]),
        ]:
            if not group:
                print(label, 0)
            else:
                print(label, len(group), 'median turn', round(median(e['turn'] for e in group), 3),
                      'peak', round(max(e['turn'] for e in group), 3),
                      'changed degrees', sum((e['arrival']-e['departure'])%360 != 0 for e in group),
                      'mean pressure delta', round(mean(e['pressureDelta'] for e in group), 5),
                      'median max drag gap', round(median(e['maxDragGap'] for e in group), 5))
        print('fresh pairs', len(fresh), 'extra stops', sum(len(r['veto']) for r in fresh),
              'arrival/departure means, departure lower/equal/higher')
        for metric in fresh[0]['arrival']:
            a, b = ([r[arm][metric] for r in fresh] for arm in ('arrival', 'departure'))
            print(metric, round(mean(a), 6), round(mean(b), 6),
                  *(sum((y>x)-(y<x) == sign for x,y in zip(a,b)) for sign in (-1,0,1)))
        if room == 'corner':
            for seed in sorted({r['seed'] for r in fresh}):
                group = [r for r in fresh if r['seed'] == seed]
                print(seed, 'corner stall delta',
                      sum(r['departure']['stalls']-r['arrival']['stalls'] for r in group))
            for r in fresh:
                if r['veto']:
                    print('extra stops', r['arena'], r['seed'], r['veto'])


if __name__ == '__main__':
    report(load(HOME / 'boundary.json'))
