"""Ground truth stays in this module and the evaluator."""

import json
import random
from pathlib import Path

FAMILIES = {
    "timing": ("before", "after", "deadline", "weather"),
    "review": ("claim", "trace", "noise", "witness"),
    "research": ("prediction", "observation", "alternative", "cause"),
}
SPLITS = {"dev": (11, 24), "validation": (29, 12), "transfer": (47, 24)}
ARCHIVE = Path(__file__).resolve().parents[1] / "information/handoff"


def replay():
    saved = json.loads((ARCHIVE / "latest.json").read_text())
    results = {}
    for mode in ("inline", "summary", "link"):
        for key in "BRKFTJ":
            rows = (ARCHIVE / f"{key}.txt").read_text().splitlines()[1:]
            [(name, delta)] = [
                (n, int(a) - int(b)) for n, a, b in (row.split() for row in rows) if int(a) > int(b)
            ]
            answer = saved[mode + key + "2"]["reply"].strip()
            results[mode + key] = {
                "expected": f"{name} {delta}",
                "answer": answer,
                "correct": answer == f"{name} {delta}",
            }
    return results


def generate(split, limit=None, seed=None):
    default, count = SPLITS[split]
    seed = seed if seed is not None else default
    fresh = split == "transfer"
    rng = random.Random(seed)
    for family, fields in FAMILIES.items():
        for i in range(min(count, limit or count)):
            a, b, c, change = rng.sample(range(11, 97), 4)
            if i % 4 == 2:
                b = a
            subject = rng.choice(("Ibis", "Tern", "Lynx") if fresh else ("Kit", "Max", "Pip"))
            yield {
                "id": f"{split}-{seed}-{family}-{i}",
                "family": family,
                "check_present": bool(i % 2),
                "split": split,
                "subject": subject,
                "fields": fields,
                "values": [a, b, c],
                "change": change,
                "fresh": fresh,
                "ending": ("Filed.", "No further notes.", "")[i % 3] if fresh else "End.",
            }


def task(case):
    x, y, z, missing = case["fields"]
    a, b, c = case["values"]
    d = case["change"]
    known = lambda v: str(v) if v is not None else "UNKNOWN"
    relation = "UNKNOWN" if None in (a, b) else ("YES" if b < a else "NO")
    if case["fresh"]:
        q = [
            f"Read the original {x}.",
            f"Was {x} greater than {y}?",
            f"Replace {x} with {d}. What value remains for {y}?",
            f"Give {missing}.",
        ]
    else:
        q = [
            f"What is {x}?",
            f"Is {y} less than {x}?",
            f"If {x} changes to {d}, what is {y}?",
            f"What is {missing}?",
        ]
    if case.get("check_present"):
        q[3] = f"Give {z}." if case["fresh"] else f"What is {z}?"
    return q, [known(a), relation, known(b), known(c) if case.get("check_present") else "UNKNOWN"]


def source(case, compact=False):
    pairs = [f"{k}={v}" for k, v in zip(case["fields"], case["values"]) if v is not None]
    if compact:
        return " ".join(pairs)
    if case.get("reverse"):
        pairs.reverse()
    if case.get("noise"):
        pairs.append("page=101")
    if case["fresh"]:
        pairs = [p.replace("=", " recorded as ") for p in pairs]
    return " ".join([case["subject"], *pairs, case["ending"]]).strip()
