"""Hold receiver addresses fixed across all three source configurations."""
import json

from .k19_audit import SOURCE, analyze
from .k19_faces import Unary, anatomy, np, torch, trial


def receivers(exclude=()):
    torch.set_num_threads(1)
    _, faces, _, _ = anatomy()
    original = Unary(faces)
    for axis in (1, 2):
        order = np.argsort(original.centres[:,axis],kind='stable')
        faces[0,order[:11]] = 1
        faces[1,order[-11:]] = 1
    faces[0,list(exclude)] = 1
    return Unary(faces).docks


def compare():
    common = receivers()
    rows = [json.loads(l) for l in SOURCE.read_bytes().splitlines()]
    summary = dict(docks=common, panels={})
    for j,key in enumerate('xyz'):
        group = []
        for row in rows:
            before = row[key]
            after = trial(before['seed'],j,common=common)
            assert dict(after,cuts=before['cuts']) == before
            for pair,new in zip(before['cuts'],after['cuts'],strict=True):
                if pair:
                    assert dict(new,scores=pair['scores']) == pair
                else:
                    assert new is None
            group.append(after)
        summary['panels'][key] = dict(report=analyze(group),cuts=[r['cuts'] for r in group])
    return summary


if __name__ == '__main__':
    print(json.dumps(compare(),allow_nan=False))
