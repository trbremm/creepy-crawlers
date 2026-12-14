"""Compare selected lessons with blind reset sets on the same consumers."""
import json
from itertools import combinations

from .discover import learn, LETTERS
from .generation2 import partitions, consumer, verify
from .audit2 import audit


def run(code, q, policy):
    source = consumer(code, q)
    cache = {}

    def ask(word):
        if word not in cache:
            cache[word] = source(word)
        return cache[word]

    seeds = []
    if policy == "sets":
        seeds = ["".join(w) for w in combinations(LETTERS, q-1)]
    if policy == "cycle":
        seeds = [LETTERS[i:]+LETTERS[:i] for i in range(len(LETTERS))]
    history = []
    dummy = {(s, c): 0 for s in (0, 1) for c in LETTERS}
    for _ in range(16):
        m, _, samples = learn(ask, lessons=seeds)
        result = audit(code, q, m, dummy, samples)["discovered"]
        bad = min(result["shortest"].values(), key=lambda w: (len(w), w), default=None)
        history.append(dict(states=len(m.answers), queries=len(cache),
                            pairs=result["reachable"], failure=bad))
        if policy != "retain" or not bad or bad[:-1] in seeds:
            break
        seeds.append(bad[:-1])
    return dict(steps=verify(m), history=history)


def experiment():
    panel = [dict(code=code, quorum=q, policy=p, **run(code, q, p))
             for q in (3, 4) for code in (*partitions(), "deliveries")
             for p in ("sets", "cycle", "retain")]
    ordered = lambda w: w.startswith("BAC")
    cases = {}
    for depth, seeds in [(1, ["".join(w) for w in combinations(LETTERS, 2)]), (2, [])]:
        m, _, samples = learn(ordered, depth, lessons=seeds)
        cases[depth] = dict(words=len(samples), states=len(m.answers), ABC=m("ABC"), BAC=m("BAC"))
    return dict(panel=panel, ordered=cases)


if __name__ == "__main__":
    print(json.dumps(experiment(), indent=2))
