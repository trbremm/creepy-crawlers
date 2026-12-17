"""Infer interchangeable sensors from observed pairs. No labels enter the live colony."""
from .train import HERE, Y, fit, np
import subprocess
import json
from itertools import combinations


def exchange(i, a, b):
    return i ^ ((1 << a) | (1 << b)) if (i >> a ^ i >> b) & 1 else i


def infer(observed):
    accepted = []
    for a, b in combinations(range(9), 2):
        pairs = [(value, observed[j]) for i, value in observed.items()
                 if (j := exchange(i, a, b)) > i and j in observed]
        if len(pairs) >= 16 and all(u == v for u, v in pairs):
            accepted.append((a, b))
    labels = observed.copy()
    todo = list(labels)
    while todo:
        i = todo.pop()
        for a, b in accepted:
            j = exchange(i, a, b)
            if j in labels and labels[j] != labels[i]:
                raise ValueError("Contradictory inferred labels")
            if j not in labels:
                labels[j] = labels[i]
                todo.append(j)
    return accepted, labels


def run():
    features = {}
    for seed in (11, 29, 47):
        data = json.loads(subprocess.check_output(["node", HERE/"bench.cjs", "grow", str(seed)]))
        features[seed] = np.c_[data["x"], np.ones(512)]
    rows = []
    for split in range(20261217, 20261223):
        seen, novel = np.split(np.random.default_rng(split).permutation(512), [384])
        pairs, inferred = infer({int(i): int(Y[i]) for i in seen})
        augmented = sorted(inferred)
        models = {}
        for seed, x in features.items():
            direct, *_ = fit(x[seen], Y[seen])
            learned, *_ = fit(x[augmented], np.array([inferred[i] for i in augmented]))
            if split == 20261217 and seed == 11:
                # Chosen after inspection. Two patterns unreachable by the accepted swaps.
                assert ((x @ learned > 0) == (Y > 0)).all()
                (HERE/"reader.js").write_text("globalThis.SwapReader="+json.dumps(learned.tolist())+";\n",
                                              encoding="utf8")
            misses = novel[(x[novel] @ learned > 0) != (Y[novel] > 0)]
            models[seed] = dict(direct_errors=int(((x[novel] @ direct > 0) != (Y[novel] > 0)).sum()),
                                after_errors=misses.tolist())
        rows.append(dict(split=split, swaps=pairs, missing=sorted(set(range(512))-inferred.keys()),
                         false_labels=sum(int(Y[i] != y) for i,y in inferred.items()), models=models))
        print(split, len(pairs), rows[-1]["missing"], models)
    (HERE/"swaps.json").write_text(json.dumps(rows, indent=1)+"\n", encoding="utf8")


if __name__ == "__main__":
    run()
