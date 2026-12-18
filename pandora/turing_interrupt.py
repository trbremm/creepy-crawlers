"""Wave interruption diagnostic. Run python -m pandora.turing_interrupt."""
import json
from concurrent.futures import ThreadPoolExecutor
from .turing_gate import LAB, partition, batch, score, call


def study(seed, dest=LAB/'interrupted'):
    def run(**data):
        return call(seed, interrupted=True, **data)
    train, test = partition(seed)
    lessons = [dict(e, delay=i % 2) for i, e in enumerate(batch(train, True))]
    dest.mkdir(exist_ok=True, parents=True)
    report = {}
    for arm in ['local', 'uncalibrated', 'search', 'fit']:
        state = run(lessons=lessons, arm=arm, weights=[0]*4)
        if arm in ['local', 'search']:
            (dest/f'{arm}-{seed}.json').write_text(json.dumps(state,separators=(',',':'))+'\n')
        results = []
        for delay in (0, 1, 2):
            packets = [dict(e, delay=delay) for e in batch(test)]
            out = run(state=state, episodes=packets)
            donors = out[1:]+out[:1]
            assert all(e['graft'] == d['replies'] for e,d in zip(out, donors))
            metrics = score(test, [e['replies'] for e in out])
            metrics.update(codes=len({tuple(e['contacts']) for e in out}),
                           changed=sum(e['replies'] != e['graft'] for e in out),
                           correct_transfer=sum(e['replies'] != e['graft'] and
                              e['graft']==d['answers'] and e['graft']!=t['answers']
                              for e,t,d in zip(out,test,test[1:]+test[:1])),
                           frozen=score(test,[e['frozen'] for e in out])['whole'],
                           transitions=list(map(sum,zip(*(e['events'] for e in out)))))
            results.append(metrics)
        report[arm] = results
    return report


if __name__ == '__main__':
    seeds = [11,29,47]
    with ThreadPoolExecutor(3) as pool:
        report = dict(zip(seeds,pool.map(study,seeds)))
    (LAB/'interrupted/results.json').write_text(json.dumps(report,indent=2)+'\n')
    for arm in report[11]:
        print(arm, {k:sum(e[k] for r in report.values() for e in r[arm][:2])
                    for k in ['whole','pairs','events','changed','correct_transfer','frozen','codes']})
