"""Paired availability cuts, preserving the original field and costs."""
import json
from .scaffold_cart import OUT, PATHS, exam, prepare, block
from volumes.motor_branch import MotorBranch


def probe(row):
    seed = row['seed']
    baseline = json.loads((OUT/f'{seed}.json').read_bytes())
    born = prepare(row).checkpoint()
    twins = []
    for polarity in (0,1):
        arms = {}
        for arm in ('request','intermittent'):
            net = MotorBranch.restore(born)
            run = block(net,5000+seed,polarity,arm)
            if arm=='request':
                assert run == baseline['twins'][polarity][arm]
            arms[arm] = dict(run=run, before=exam(net,polarity,'before'),
                             after=exam(net,polarity,'after'))
        twins.append(arms)
    return dict(seed=seed,twins=twins)


if __name__ == '__main__':
    import sys
    lo,hi = map(int,sys.argv[1:])
    for row in json.loads(PATHS.read_bytes()):
        if lo<=row['seed']<hi:
            r = probe(row)
            (OUT/f"cuts-{r['seed']}.json").write_text(json.dumps(r)+'\n',encoding='utf8')
            print(r['seed'],flush=True)
