"""Offline phrase proposals for a bounded noun shelf. No automatic knowledge writes."""
import argparse
import random
import re
from collections import Counter

from .meal import SEEDS, UP, digest, food, ouro_meal, worker

BASE = (("is a kind of", "forward"), ("includes", "reverse"),
        ("is not a kind of", "skip"), (".", "skip"))
PART = BASE + (("is a part of", "skip"),)
TYPE = PART + (("is a type of", "forward"),)


def distance(a, b):
    """Unit edits between token sequences."""
    row = list(range(len(b)+1))
    for i, x in enumerate(a, 1):
        prev, row = row, [i]
        for j, y in enumerate(b, 1):
            row.append(min(row[-1]+1, prev[j]+1, prev[j-1]+(x != y)))
    return row[-1]


def classify(phrase, examples):
    words = re.findall(r"[\w-]+|[^\w\s]", phrase.casefold())
    scores = [(distance(words, text.split()), label, text) for text, label in examples]
    best = min(d for d, _, _ in scores)
    nearest = [(label, text) for d, label, text in scores if d == best]
    labels = {label for label, _ in nearest}
    action = next(iter(labels)) if best <= 1 and len(labels) == 1 else "ask"
    return action, best, nearest


def read(text, names, examples):
    # The index knows spellings only. No parent IDs or annotated sentence spans.
    alternatives = "|".join(map(re.escape, sorted(names, key=lambda x: (-len(x), x))))
    index = re.compile(r"(?<![\w-])(?:"+alternatives+r")(?![\w-])")
    text = text.casefold()
    hits = list(index.finditer(text))
    for a,b in zip(hits, hits[1:]):
        phrase = text[a.end():b.start()].strip()
        action, _, _ = classify(phrase, examples)
        pair = None
        if action in ("forward", "reverse"):
            pair = (a[0], b[0]) if action == "forward" else (b[0], a[0])
        yield phrase, action, pair


def study(seed):
    source = food("wordnet")+"".join(f"A {p} is a kind of {v}.\n" for p,(_,v) in UP.items())
    facts = {f["child"]: f["parent"] for f in digest(source)["facts"]}
    leaves = sorted(facts.keys()-set(facts.values()))
    board = ouro_meal.grow(ouro_meal.write())
    names = sorted(set(facts) | set(facts.values()) | {"the rig"})
    rng = random.Random(seed)
    addr = dict(zip(names, rng.sample(board["sites"], len(names))))
    order = sorted(facts)
    rng.shuffle(order)
    # A fictional installation. Membership in the rig is never a taxonomic edge.
    lines = []
    for i, x in enumerate(order):
        y = facts[x]
        lines.append([f"A {x} is a kind of {y}.", f"A {x} is a type of {y}.",
                      f"{y} also includes {x}.", f"A {x} is another type of {y}."][i%4])
    lines.extend(f"A {x} is a part of the rig." for x in leaves)
    lines.extend(f"A {x} is part of the rig." for x in leaves)
    lines.extend(f"A {x} is not a kind of the rig." for x in leaves)
    text = " ".join(lines)
    truth = set(facts.items())
    jobs, stats = [], {}
    for mode, examples in [("strict", None), ("base", BASE), ("part", PART),
                           ("type", TYPE), ("joined", TYPE)]:
        if examples is None:
            rows = digest("\n".join(lines))
            pairs = [(r["child"], r["parent"]) for r in rows["facts"]]
            uncertain = len(rows["skipped"])
        else:
            proposals = list(read(text, names, examples))
            pairs = [pair for _,_,pair in proposals if pair]
            uncertain = Counter(action for _,action,_ in proposals)["ask"]
        stream = []
        for x,y in pairs:
            stream.extend([addr[x], addr[y]])
            if mode != "joined":
                stream.append(None)
        jobs.append(dict(stream=stream))
        stats[mode] = [len(set(pairs)&truth), sum(p not in truth for p in pairs), uncertain]
    contacts = worker(board, jobs)
    queries = [addr[x] for x in leaves]
    replies = worker(board, [dict(contacts=c, queries=queries) for c in contacts])
    for key, answers in zip(stats, replies):
        stats[key].extend([sum(a == addr[facts[x]] for x,(a,b) in zip(leaves, answers)),
                           sum(b == addr[facts[facts[x]]] for x,(a,b) in zip(leaves, answers))])
    return stats


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--phrase", help="Inspect a phrase between two known nouns")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.check:
        assert [classify("is a type of", x)[0] for x in (BASE, PART, TYPE)] == [
            "forward", "ask", "forward"]
        assert classify("is another type of", TYPE)[0] == "forward"
        assert classify("is part of", TYPE)[0] == "skip"
        # Document the unsafe prediction. No adoption into an automatic writer.
        assert classify("never includes", TYPE)[0] == "reverse"
        correction = TYPE + (("never includes", "skip"),)
        assert classify("never includes", correction)[0] == "skip"
        assert classify("also includes", correction)[0] == "ask"
    if args.phrase:
        for examples in (BASE, PART, TYPE):
            print(classify(args.phrase, examples))
    else:
        for seed in SEEDS:
            scores = study(seed)
            print(seed, scores)
            if args.check:
                assert scores["base"] == [21, 24, 31, 0, 0]
                assert scores["part"] == [14, 0, 14, 12, 5 if seed == 127 else 6]
                assert scores["type"] == [28, 0, 0, 24, 24]
                assert scores["joined"] == [28, 0, 0, 24, 0 if seed == 127 else 6]
                assert scores["strict"] == ([7, 0, 93, 7, 0] if seed == 137 else [7, 0, 93, 6, 1])
