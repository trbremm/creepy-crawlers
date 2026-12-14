"""Run from the root with python -m review_order.replay, assertions enabled."""
from collections import Counter
from itertools import combinations
import json
from pathlib import Path
import subprocess

from librarian.addresses import compile_controller, develop, load

HERE = Path(__file__).resolve().parent
SLOTS = range(8)
RULES = range(4)


def cases(first):
    data = json.loads(subprocess.check_output(["node", HERE / "columns.mjs", str(first)]))
    rows = data["rows"]
    assert [(r["seed"], r["swap"]) for r in rows] == [
        (seed, swap) for seed in range(first, first + 12) for swap in range(4)]
    if first == 38:
        saved = (HERE.parent / "spend_gate/rows.jsonl").read_text().splitlines()
        for row, line in zip(rows, saved, strict=True):
            old = json.loads(line)
            assert (row["seed"], row["swap"], row["loss"], row["bits"][2]) == (
                old["seed"], old["swap"], old["residual"], old["extend"])
    decks = [[tuple(r["bits"]) for r in rows[i:i+8]] for i in range(0, 48, 8)]
    data["costs"] = {key: sum(r[key] for r in rows)
                     for key in ("fitCost", "gateCost", "scanCost", "seen")}
    return data, decks


def signatures(deck, pair):
    return ["".join(str(deck[i][rule]) for i in pair) for rule in RULES]


def diagnose(key, answers):
    # The receiver gets only the answer string, never its position in answers.
    return [key.index(s) if key.count(s) == 1 else None for s in answers]


def unique(keys):
    return sum(k is not None for k in diagnose(keys, keys))


def freeze(decks, choose):
    def score(pair):
        return sum(unique(signatures(d, pair)) for d in decks)
    fixed = max(combinations(SLOTS, 2), key=score)
    plans = []
    for deck in decks:
        first = next(i for i in SLOTS if len(set(deck[i])) > 1)
        prefix = choose(deck)
        pair = (prefix + [i for i in SLOTS if i not in prefix])[:2]
        orders = dict(file=[0, 1], informative=[first, next(i for i in SLOTS if i != first)],
                      librarian=pair, fixed=list(fixed))
        plans.append({name: dict(pair=order, key=signatures(deck, order))
                      for name, order in orders.items()})
    return plans


def replay():
    choose, steps = compile_controller(develop(load()))
    repeated = [(1, 0, 0, 0)] * 8
    assert choose(repeated) == [0]
    assert unique(signatures(repeated, [0, 1])) == 1
    early, decks = cases(38)
    plans = freeze(decks, choose)
    fresh, tests = cases(86)
    assert early["gene"] == fresh["gene"]
    totals = {name: Counter() for name in plans[0]}
    ceilings = []
    for j, (plan, deck) in enumerate(zip(plans, tests, strict=True)):
        ceilings.append(unique(signatures(deck, SLOTS)))
        for name, item in plan.items():
            pair, key = item["pair"], item["key"]
            answers = signatures(deck, pair)
            guesses = diagnose(key, answers)
            item.update(answers=answers, guesses=guesses)
            t = totals[name]
            t.update(early=unique(key), relabeled=unique(answers),
                     correct=sum(g == i for i, g in enumerate(guesses)),
                     wrong=sum(g is not None and g != i for i, g in enumerate(guesses)),
                     abstain=guesses.count(None))
            for i in pair:
                row = fresh["rows"][8*j+i]
                t["checkedCost"] += row["fitCost"] + row["gateCost"] + row["scanCost"]
    assert totals["file"] == totals["informative"]
    assert all(t["correct"] + t["wrong"] + t["abstain"] == 24 for t in totals.values())
    return dict(rules=["always", "never", "midpoint", "scan32"], stepsPerDeck=steps,
                early=early, fresh=fresh, plans=plans, totals=totals, allEight=ceilings)


if __name__ == "__main__":
    print(json.dumps(replay(), indent=2))
