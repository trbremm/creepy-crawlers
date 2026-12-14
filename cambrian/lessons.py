"""Teach a resettable receiver with a prefix. No extra symbols at deployment."""
import json
from .discover import learn, LETTERS
from .generation2 import partitions, consumer, verify
from .audit2 import audit


def compare(code, quorum):
    probe = consumer(code, quorum)
    dummy = {(s, c): 0 for s in (0, 1) for c in LETTERS}

    def check(m, data):
        return audit(code, quorum, m, dummy, data)["discovered"]

    cold, _, initial = learn(probe)
    report = check(cold, initial)
    first = report["shortest"].get("fn", "")
    results = {}
    for name, depth, lessons in (("cold", 1, ()), ("uniform", quorum-1, ()),
                                 ("guided", 1, (first[:-1],)), ("blind", 1, (LETTERS,))):
        m, _, data = learn(probe, depth, lessons=lessons)
        result = check(m, data)
        results[name] = dict(states=len(m.answers), queries=len(initial.keys() | data.keys()),
                             max_length=max(map(len, data)), failure=result["shortest"],
                             steps=verify(m))
    return dict(code=code, quorum=quorum, reference_pairs=report["reachable"], results=results)


def experiment():
    return [compare(code, q) for q in (3, 4) for code in (*partitions(), "deliveries")]


if __name__ == "__main__":
    print(json.dumps(experiment(), indent=2))
