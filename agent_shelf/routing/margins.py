"""Probe whether winner and margin stay distinct as the menu moves."""
from itertools import permutations
import json
import argparse

from collect import HOME, collect
from intent import LABELS, MENU, GRAMMAR, brief, calc, operands

ORDERS = list(permutations(range(3)))
SYSTEMS = [brief([MENU[i] for i in order]) for order in ORDERS]
NAMES = ["".join(LABELS[i][0] for i in order) for order in ORDERS]
# Independent answer key in GAP, MAX order.
SCENES = [
    ("beads", "Ivy gathered {} beads and Leo gathered {} beads.", 34, 13,
     "How many did the winner lead by?", "How many did the winner gather?", (21, 34)),
    ("quiz", "Owls scored {} points and Lynx scored {} points.",
     32, 24, "By how many points did the winner win?", "How many points did the winner score?", (8, 32)),
    ("race", "Mia completed {} laps and Jo completed {} laps.",
     17, 12, "How many laps ahead was the winner?", "How many laps did the winner complete?", (5, 17)),
    ("selected", "Red collected {} tokens and Blue collected {} tokens.",
     27, 11, "How many did the winner lead by?", "How many did the winner collect?", (16, 27)),
]


def cases(split):
    for name, template, high, low, gap, count, targets in SCENES:
        for side, values in enumerate([(high, low), (low, high)]):
            if side and name == "selected":
                continue
            for label, question, target in zip(("GAP", "MAX"), (gap, count), targets):
                q = template.format(*values) + " " + question
                assert [op for op in LABELS if calc(op, *operands(q)) == target] == [label]
                yield f"{name}-{side}-{label}", q, target


def word_control():
    import numpy as np
    from director import SEEDS, features
    from score_intent import predict

    pairs = {}
    with np.load(HOME / "intent2" / "dispatch.npz") as net:
        vocab = net["vocab"].tolist()
        for key, q, _ in cases(None):
            pair, label = key.rsplit("-", 1)
            x = features([q], vocab)
            pairs.setdefault(pair, {})[label] = dict(
                present=[w for w, flag in zip(vocab, x[0]) if flag],
                choices=[predict(net, f"text_{s}", x) for s in SEEDS])
    for row in pairs.values():
        row["collision"] = row["GAP"]["present"] == row["MAX"]["present"]
    return dict(seeds=SEEDS, pairs=pairs)


def read(folder, key, q, index, systems=SYSTEMS):
    path = folder / f"{key}-{index}.json"
    record = json.loads(path.read_text())
    expected = (f"<|im_start|>system\n{systems[index]}<|im_end|>\n"
                f"<|im_start|>user\n{q}<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n")
    if (record["prompt"] != expected or record["grammar"] != GRAMMAR
            or not 0 < record["tokens"] <= 12):
        raise ValueError(f"Bad prompt, grammar or length at {path}")
    return record["raw"].strip()


def summarize(rows):
    pairs = sorted({r["pair"] for r in rows})
    by_order = {}
    for i, name in enumerate(NAMES):
        hits = [r["correct"][i] for r in rows]
        base = [r["correct"][0] for r in rows]
        by_order[name] = dict(
            hits=sum(hits),
            both=[p for p in pairs if all(r["correct"][i] for r in rows if r["pair"] == p)],
            gained=[r["key"] for r, a, b in zip(rows, hits, base) if a and not b],
            lost=[r["key"] for r, a, b in zip(rows, hits, base) if b and not a])
    return dict(by_order=by_order,
                robust=[p for p in pairs if all(p in v["both"] for v in by_order.values())],
                flips=[r["key"] for r in rows if len(set(r["labels"])) > 1],
                stable_wrong=[r["key"] for r in rows if len(set(r["labels"])) == 1
                              and not any(r["correct"])], rows=rows)


def score(folder):
    groups = {"fresh": [], "selected": []}
    for key, q, target in cases(None):
        pair, expected = key.rsplit("-", 1)
        labels = [read(folder, key, q, i) for i in range(len(ORDERS))]
        answers = [calc(label, *operands(q)) for label in labels]
        correct = [op == expected for op in labels]
        if correct != [a == target for a in answers]:
            raise ValueError(f"Dispatch mismatch at {key}")
        groups["selected" if key.startswith("selected-") else "fresh"].append(
            dict(key=key, pair=pair, question=q, target=target, labels=labels,
                 answers=answers, correct=correct))
    return dict(orders=NAMES, words=word_control(),
                **{name: summarize(rows) for name, rows in groups.items()})



CROSS_SYSTEMS = [SYSTEMS[0], SYSTEMS[-1]]


def crossed(split):
    frames = [SCENES[0], SCENES[-1]]
    for frame in frames:
        for source in frames:
            q = frame[1].format(*source[2:4]) + " " + frame[4]
            yield f"{frame[0]}-{source[2]}", q, source[-1][0]


def score_cross(folder):
    rows = {}
    for key, q, target in crossed(None):
        labels = [read(folder, key, q, i, CROSS_SYSTEMS) for i in range(2)]
        answers = [calc(label, *operands(q)) for label in labels]
        rows[key] = dict(question=q, target=target, labels=labels, answers=answers)
    return dict(orders=[NAMES[0], NAMES[-1]], rows=rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["collect", "score", "cross", "score-cross"])
    parser.add_argument("folder")
    args = parser.parse_args()
    folder = HOME / args.folder
    if args.action in ("collect", "cross"):
        source, prompts = (cases, SYSTEMS) if args.action == "collect" else (crossed, CROSS_SYSTEMS)
        collect(folder, ["pairs"], source, systems=prompts,
                role_grammars=(GRAMMAR,) * len(prompts))
    else:
        replay = score if args.action == "score" else score_cross
        print(json.dumps(replay(folder), indent=2))
