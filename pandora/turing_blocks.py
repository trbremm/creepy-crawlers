"""Action and credit controls for frozen interrupted-wave pupils."""
from concurrent.futures import ThreadPoolExecutor
import json
from .turing_gate import LAB, partition, batch, score, call


def study(seed):
    train, test = partition(seed)
    dest = LAB/'interrupted'
    state = json.loads((dest/f'search-{seed}.json').read_text())
    lessons = [dict(e, delay=i % 2) for i, e in enumerate(batch(train, True))]
    packets = [dict(e, delay=d) for d in (0, 1) for e in batch(test)]
    rows = test*2

    def run(**data):
        return call(seed, interrupted=True, **data)

    scrambled = run(lessons=lessons, arm='scramble')
    result = {}
    for key, model in [('ordinary',state), ('scrambled',scrambled)]:
        answers = run(arm='block', state=model, episodes=packets)
        result[key] = score(rows, answers)['whole']
    for action in ['create','change','prune']:
        for recall in (False,True):
            answers = run(arm='block', state=state, episodes=packets,
                          block=action, onlyRecall=recall)
            result[action+('_recall' if recall else '_all')] = score(rows,answers)['whole']
    # Pair all histories sharing their final observed symbol and wait.
    # Reuse the same held cases. These unordered pairs are not independent.
    totals = dict(pairs=0, both=0, distinct=0)
    example = None
    for delay in (0,1):
        for i,a in enumerate(test):
            for j,b in enumerate(test[:i]):
                if a['observations'][-1]!=b['observations'][-1] or a['answers']==b['answers']:
                    continue
                pair = [dict(e,delay=delay) for e in batch([a,b])]
                x,y = run(state=state, episodes=pair)
                assert x['graft']==y['replies'] and y['graft']==x['replies']
                totals['pairs']+=1
                totals['distinct']+=x['replies']!=y['replies']
                if x['replies']==a['answers'] and y['replies']==b['answers']:
                    totals['both']+=1
                    if example is None:
                        example = dict(inputs=pair, replies=[x['replies'],y['replies']],
                                       contacts=[x['contacts'],y['contacts']])
    return dict(result, matched=totals, example=example)


if __name__ == '__main__':
    seeds = [11,29,47]
    with ThreadPoolExecutor(3) as pool:
        report = dict(zip(seeds,pool.map(study,seeds)))
    (LAB/'interrupted/controls.json').write_text(json.dumps(report,indent=2)+'\n')
    print({k:sum(r[k] for r in report.values()) for k in report[11] if k not in ('example','matched')})
    print([r['matched'] for r in report.values()])
