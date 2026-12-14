"""Replay frozen protocols and check the full transition graph."""
import json
from itertools import combinations, permutations, product
import torch

from .dialect import ROOT, WORLD, Q, QUESTIONS, EDGES, FLIP, Y, freeze, distinguish, refine


def proof(d):
    # Disjoint union of reference worlds and emitted symbols.
    edges = dict(EDGES)
    for s in range(4):
        moves = {q: (d["r"][s][i], s) for i, q in enumerate(QUESTIONS[3:])}
        moves.update({"flip "+name: (None, d["u"][s][i]) for i, name in enumerate("ABC")})
        edges[s] = moves
    classes = refine(edges)
    return [distinguish(edges, x, s) for x, s in zip(WORLD, d["w"]) if classes[x] != classes[s]]


def test(d):
    w, r, u = (torch.tensor(d[k]) for k in ("w", "r", "u"))
    after = u[w]
    two = u[after]
    failures = proof(d)
    collisions = [(x, y, distinguish(EDGES, x, y))
                  for (x, a), (y, b) in combinations(zip(WORLD, d["w"]), 2)
                  if a == b and distinguish(EDGES, x, y)]
    # Swap the names B and C after sending. Target order AB AC BC now means AC AB BC.
    changed = Y[:, [1, 0, 2]]
    return dict(native=int((r[w] == Y).sum()), flip=int((r[after] == Y[FLIP]).sum()),
                two=int((r[two] == Y[FLIP[FLIP]]).sum()),
                reversed=int((torch.tensor(d["reverse"])[w] == Y).sum()),
                stale=int((r[w] == changed).sum()), routed=int((r[w][:, [1, 0, 2]] == changed).sum()),
                collisions=collisions, failures=failures, used=len(set(d["w"])))


def swap(a, b):
    # Migrate a live packet. Fit only on the four A=0 states. Score A=1 after two edits.
    trans = dict(zip(a["w"][:4], b["w"][:4]))
    assert len(set(trans.values())) == len(trans) == 4
    aligned = dict(b, w=[trans[s] for s in a["w"]])
    assert not proof(aligned)
    result = []
    for mapping in (list(range(4)), trans):
        hits = 0
        for x, f, g in product(range(4, 8), range(3), range(3)):
            s = a["u"][a["w"][x]][f]
            s = b["u"][mapping[s]][g]
            hits += int((torch.tensor(b["r"][s]) == Y[FLIP[FLIP[x, f], g]]).sum())
        result.append(hits)
    return dict(raw=result[0], translated=result[1], translation=trans)


def larger(a, b):
    # A,B,C and C,D,E share C. A learned third pass compares two local replies.
    def ask(team, bits, i, j):
        s = team["w"][WORLD.index(bits)]
        return team["r"][s][Q.index((i, j))]
    local = cross = 0
    for bits in product(range(2), repeat=5):
        for i, j in combinations(range(5), 2):
            target = bits[i] ^ bits[j]
            if j <= 2:
                local += ask(a, bits[:3], i, j) == target
            elif i >= 2:
                local += ask(b, bits[2:], i-2, j-2) == target
            else:
                x = ask(a, bits[:3], i, 2)
                y = ask(b, bits[2:], 0, j-2)
                cross += ask(a, (x, y, 0), 0, 1) == target
    return dict(local=local, cross=cross)


def audit():
    teams = {path.stem: freeze(path) for path in sorted(ROOT.glob("*.pt"))}
    for key, d in teams.items():
        d.update(test(d))
        print(key, len(d["collisions"]), *(d[k] for k in ("native", "flip", "two", "reversed", "stale")))
    exact = [k for k in teams if k.startswith("stage") and not teams[k]["failures"]]
    results = {}
    for i, j in permutations(exact, 2):
        a, b = teams[i], teams[j]
        results[i+"-"+j] = dict(**swap(a, b), **larger(a, b))
    print(results)
    (ROOT/"report.json").write_text(json.dumps(dict(teams=teams, transfers=results), indent=2)+"\n")


if __name__ == "__main__":
    torch.set_num_threads(1)
    audit()
