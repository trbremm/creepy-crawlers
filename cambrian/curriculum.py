"""First successful curriculum in lexicographic combination order. Audit before reuse."""
from itertools import combinations, permutations
import json
import sys

from .discover import learn, LETTERS
from .generation2 import partitions, consumer, verify
from .audit2 import audit


def trial(seeds, code=LETTERS, q=4, *, compile_board=False):
    memory, _, data = learn(consumer(code, q), lessons=seeds)
    dummy = {(s, c): 0 for s in (0, 1) for c in LETTERS}
    proof = audit(code, q, memory, dummy, data)["discovered"]
    result = dict(words=len(data), states=len(memory.answers), failure=proof["shortest"])

    if compile_board:
        result["steps"] = verify(memory)
    return result


def search():
    pool = list(map("".join, permutations(LETTERS)))
    fits = calls = 0
    for n in range(1, 5):
        for seeds in combinations(pool, n):
            result = trial(seeds)
            fits += 1
            calls += result["words"]
            if not result["failure"]:
                return seeds, fits, calls
    raise AssertionError("No curriculum")


def experiment():
    triples = ["ABC", "ABD", "ACD", "BCD"]
    edits = {"+".join(extra): trial(triples+list(extra))
             for n in range(4) for extra in combinations(("AD", "BD", "CD"), n)}
    seeds, fits, calls = search()
    tests = []
    for q in (3, 4):
        for code in (*partitions(), "deliveries"):
            result = trial(seeds, code, q, compile_board=True)
            tests.append(dict(code=code, q=q, **result))
    return dict(edits=edits, seeds=seeds, fits=fits, calls=calls, tests=tests)


if __name__ == "__main__":
    result = trial(sys.argv[1:], compile_board=True) if sys.argv[1:] else experiment()
    print(json.dumps(result, indent=2))
