"""Run python -B -m pandora.third_touch for the #802 matched replay."""
from itertools import permutations
import json
from pathlib import Path
import random
from .question_buds import school, BOOK, score, stop_value


def capacity(rows, book):
    return len({tuple((p, book[i][p]) for p in path) for i, (path, _) in enumerate(rows)})


def trial(seed, baseline):
    reference = school(seed, -1, True)
    assert reference == baseline
    rng = random.Random(802000 + seed)
    ids, ports = list(range(8)), list(range(4))
    rng.shuffle(ids)
    rng.shuffle(ports)
    book = [''.join(BOOK[i][p] for p in ports) for i in ids]
    assert ports not in ([0,1,2,3], [1,2,3,0], [3,2,1,0])
    audit = dict(ids=ids, ports=ports, book=book)
    fresh = school(seed, None, True, ordered=book, audit=audit)
    live = fresh['rows']
    ceiling = max(stop_value(book, order) for order in permutations(range(4))) / 8
    audit.update(native_capacity=capacity(live, book), fixed_stop=ceiling)
    if fresh['swapped'] is not None:
        other = audit['substitution']
        for (a, _), (b, _) in zip(live, other, strict=True):
            assert len(a) == len(b) == 3 and a[:2] == b[:2] and a[2] != b[2]
        assert sorted(a[2] for a, _ in live) == sorted(b[2] for b, _ in other)
        audit.update(swap_capacity=capacity(other, book),
                     swap_net=score(other, book)['net'])
    print(seed, ports, fresh['live'], fresh['swapped'], audit.get('swap_capacity'), flush=True)
    return dict(reference=reference, fresh=fresh, **audit)


if __name__ == '__main__':
    source = json.loads(Path('results/2026-12-18/1739-question-birth.json').read_bytes())
    refs = {r['seed']: r for r in source if r['shift'] == -1 and r['revisit']}
    rows = [trial(seed, refs[seed]) for seed in (83, 101, 137)]
    path = Path('results/2026-12-19/1344-third-touch.json')
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(rows, indent=1)+'\n')
