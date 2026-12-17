"""Review both published records without launching the studio."""
import json
from .studio_study import ROOT, CLOCK, next_plan, fingerprint, review, require


def summary(first, second):
    require(next_plan(first) == CLOCK, 'unexpected continuation')
    require(second.get('trigger') == fingerprint(first), 'different pilot record')
    require(second.get('question') == 'clock', 'wrong follow-up')
    review(second, CLOCK)
    scores = second['result']['pilot_mae']
    require(scores.count(max(scores)) == 1, 'no unique follow-up')
    for name, row in [('Mount',first),('Clock',second)]:
        result = row['result']
        print(name, result['selected'], 'pilot errors', result['pilot_mae'])
        for key in ('benefit','beyond_sham'):
            metric = result[key]
            print(key, metric['decision'], round(metric['mean'],3), 'px,',
                  metric['above'], 'of 4 at or above 2 px')
        for side in ('on_stats','off_stats'):
            cases = [v[side] for v in row['confirmation'][::2]]
            print(side, 'overlap frames',sum(x['overlap'] for x in cases),
                  'recovery starts',[x['recovery'] for x in cases])
    print(second['limits'])


if __name__ == '__main__':
    folder = ROOT/'oppenheimer/results'
    summary(*(json.loads((folder/f'studio-{name}.json').read_text())
              for name in ('study','clock')))
