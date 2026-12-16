"""Paired integer-channel probes. Historical misses stay separate."""
import json
import sys
from collect import HOME, collect, cases

GRAMMAR = "root ::= [0-9]+"
OLD = HOME / "first"
PAIRS = [(6, 17), (23, 8), (14, 32), (35, 19)]
TEXT = [
    ("A jar holds {} beans. I drop in {} more. How many beans are in the jar now?",
     "One jar has {} beans and another has {}. How many more does the fuller jar have?",
     "Two jars contain {} and {} beans. How many are in the fuller jar?"),
    ("Give the combined total for teams with {} and {} points.",
     "What is the margin of victory for teams with {} and {} points?",
     "Of teams scoring {} and {} points, report the higher score."),
    ("A path has sections of {} and {} metres. Give the sum of their lengths.",
     "A path runs from marker {} to marker {}. Give the absolute gap in marker numbers.",
     "A path passes markers {} and {}. Give the greater marker number."),
    ("I read {} pages yesterday and {} today. How many pages over both days?",
     "I read {} pages yesterday and {} today. How many pages more on the busier day?",
     "I read {} pages yesterday and {} today. How many pages on the busier day?"),
]


def fresh():
    for i, (a, b) in enumerate(PAIRS):
        for k, text in enumerate(TEXT[i]):
            yield f"new-{i}-{k}", text.format(a,b), (a+b,abs(a-b),max(a,b))[k]


def missed():
    report = json.loads((OLD/"report.json").read_text())
    keys = {r["key"] for r in report["transfer"]["trace"] if not r["hits"]["ceiling"]}
    assert len(keys) == 7
    return [case for case in cases("transfer") if case[0] in keys]


def requests(split):
    if split == "selected":
        for key, q, t in missed():
            yield "digits-"+key, q, t
    else:
        for i, (key, q, t) in enumerate(fresh()):
            for arm in (("digits", "free") if i%2 else ("free", "digits")):
                yield arm+"-"+key, q, t


def grammar(key):
    return GRAMMAR if key.startswith("digits-") else None


if __name__ == "__main__":
    collect(HOME/sys.argv[1], ["fresh", "selected"], requests, grammar)
