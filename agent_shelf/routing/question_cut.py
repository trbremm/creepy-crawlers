"""Cut the story from the operation reader only, on the fixed two-sentence fixture."""
import argparse
import json

from collect import HOME, collect
from margins import CROSS_SYSTEMS, GRAMMAR, cases, read, calc, operands, NAMES


def tail(q):
    _, question = q.split(". ")
    return question


def unique(split):
    seen = set()
    for key, q, _ in cases(None):
        question = tail(q)
        if question not in seen:
            yield key, question, None
            seen.add(question)


def replay(folder, full):
    labels = {q: [read(folder, key, q, i, CROSS_SYSTEMS) for i in range(2)]
              for key, q, _ in unique(None)}
    result = {"distinct": labels}
    for split in ("fresh", "selected"):
        result[split] = {}
        for j, i in enumerate([0, -1]):
            rows = []
            for key, q, target in cases(None):
                if key.startswith("selected-") != (split == "selected"):
                    continue
                original = read(full, key, q, i % len(NAMES))
                cut = labels[tail(q)][j]
                before, after = [calc(op, *operands(q)) for op in (original, cut)]
                rows.append(dict(key=key, full=original, cut=cut, target=target,
                                 before=before, after=after))
            hits = lambda field: {r["key"] for r in rows if r[field] == r["target"]}
            a, b = hits("before"), hits("after")
            result[split][NAMES[i]] = dict(full=len(a), cut=len(b), gained=sorted(b-a),
                                            lost=sorted(a-b), rows=rows)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["collect", "score"])
    parser.add_argument("folder")
    parser.add_argument("full", nargs="?", default="menus1")
    args = parser.parse_args()
    folder = HOME / args.folder
    if args.action == "collect":
        collect(folder, ["cut"], unique, systems=CROSS_SYSTEMS, role_grammars=(GRAMMAR,) * 2)
    else:
        print(json.dumps(replay(folder, HOME / args.full), indent=2))
