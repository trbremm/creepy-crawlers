"""#447. Does a changed positive example set a runtime threshold?"""
from copy import deepcopy
from fractions import Fraction
import json
from pathlib import Path

from genome import check
from volumes import artifacts
from volumes.clash import host
from volumes.mixed_board import MixedRunner
from .board import N, blob, compose
from .translate import card_from_genome, genome_from_card

RESULT = Path(__file__).with_name("results") / "food_level.json"
LEVELS = (.3, .7)
PORTS = ("eye", "hunter_eye")


def examples(grown):
    # Independent diagnostic. Read only the nonzero clash example.
    return {w["senses"][0]: max(w["clash"]["situations"][0][w["senses"][0]])
            for w in check.wants_in(grown["sheet"]["scope"]) if w["does"] == "want_level"}


def descriptor(card, threshold=None):
    board = compose(card)
    if threshold is not None:
        # Positive control only. Keep the hunter on its original shared head.
        modules = board["modules"]
        head = modules["fish/food"] = deepcopy(modules["fish/head"])
        head["nodes"]["vigour__threshold"]["inputs"][1]["value"] = str(Fraction(str(threshold)))
        modules["forager"]["nodes"]["organ0"]["use"] = "fish/food"
    return board


def replay(board, port, level):
    runner = MixedRunner(board)
    trace = dict(v=[], s=[], bends=[])
    for side in (3, -3):
        runner.reset()
        row = {f"{p}{i}": level*x if p == port else 0.
               for p in PORTS for i, x in enumerate(blob(side))}
        for t in range(12):
            out = runner.step({**row, **host(t)})
            for k in ("v", "s"):
                trace[k].append(float(out[k]))
            trace["bends"].extend(float(out[f"bend{i}"]) for i in range(N))
    return trace


def audit():
    cards = []
    summary = []
    for level in LEVELS:
        card, _ = card_from_genome("011110", rider=True)
        card["numbers"]["food_seen_level"] = level
        cards.append(card)
        back, residue = genome_from_card(card)
        assert back == list(map(int, "011110"))
        again, _ = card_from_genome(back, rider=True)
        grown = check.grow(card)
        decoded = examples(grown)
        assert decoded == dict.fromkeys(PORTS, level)
        summary.append(dict(level=level, examples=decoded, bits=back,
                            standard_readback=check.say_back(grown).get("numbers.food_seen_level"),
                            lost="numbers.food_seen_level" in residue["lost"],
                            rebuilt=again["numbers"]["food_seen_level"]))
    report = dict(roundtrip=summary, arms={})
    for arm, levels in (("native", (None,None)), ("food", LEVELS), ("swap", LEVELS[::-1])):
        sources = [descriptor(c,t) for c,t in zip(cards,levels)]
        boards = [artifacts.build(d)["payload"]["board"] for d in sources]
        rows = {}
        for port in PORTS:
            for intensity in (.02,.5,1.):
                a,b = [replay(board,port,intensity) for board in boards]
                changes = {k:sum(x!=y for x,y in zip(a[k],b[k],strict=True)) for k in a}
                rows[f"{port}:{intensity}"] = dict(changed=changes,
                    vigour=[sorted(set(t["v"])) for t in (a,b)])
        report["arms"][arm] = dict(same_source=sources[0]==sources[1],
                                    same_board=boards[0]==boards[1], rows=rows)
    return report


if __name__ == "__main__":
    result = audit()
    if RESULT.exists():
        assert json.loads(RESULT.read_bytes()) == result
    else:
        RESULT.write_text(json.dumps(result, indent=2, allow_nan=False)+"\n", encoding="utf8")
    print(result["roundtrip"])
    for arm, row in result["arms"].items():
        print(arm, row["same_board"], row["rows"]["eye:0.5"], row["rows"]["hunter_eye:0.5"])
