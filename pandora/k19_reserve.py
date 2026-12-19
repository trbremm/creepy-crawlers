"""Confirm only the selected source placement on untouched material seeds."""
import json
from .k19_audit import analyze
from .k19_docks import receivers, trial


def reserve():
    common = receivers()
    alternate = receivers(common)
    assert set(common).isdisjoint(alternate)
    results = {}
    primary = None
    for name,docks in [('natural',None),('common',common),('alternate',alternate)]:
        rows = [trial(seed,1,common=docks) for seed in range(612,624)]
        if primary is not None:
            for a,b in zip(primary,rows,strict=True):
                assert a == dict(b,cuts=a['cuts'])
                for c,d in zip(a['cuts'],b['cuts'],strict=True):
                    assert c == dict(d,scores=c['scores']) if c else d is None
        primary = rows
        results[name] = dict(report=analyze(rows,612),cuts=[r['cuts'] for r in rows])
    return dict(docks=common,alternate=alternate,panels=results)


if __name__ == '__main__':
    print(json.dumps(reserve(),allow_nan=False))
