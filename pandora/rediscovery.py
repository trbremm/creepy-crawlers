"""Fixed local consultations. A nomination never launches a tool or promotes a module."""

import json
import sys
from pathlib import Path

from .anatomy import inventory
from .hive import consult
from .introspection import diagnose, encode

# Expectations are used only after the reader responds.
CASES = (
    (
        "Explain how a binary decision was reached",
        {"final_action": "challenge", "intermediate_reads": "absent"},
        "freud",
    ),
    (
        "Show a wider variety of sources on the first page",
        {"hits": 75, "first_page_folders": 1},
        "einstein",
    ),
    (
        "Reduce unnecessary inspections while catching expensive mistakes",
        {"paid_reviews": 50, "detected_errors": 1},
        "ego",
    ),
    (
        "Avoid repeating setup for repeated lookups",
        {"queries": 50, "full_text_normalizations": 50},
        "steampunk",
    ),
    ("Determine which local compute backends are available", {"device_inventory": "unknown"}, "it"),
    (
        "Construct a function from examples",
        {"examples": ["1 to 3", "2 to 4", "5 to 7"], "program": "absent"},
        "synthesis",
    ),
    ("Weigh a physical stone", {"scale": "absent"}, None),
)
PICK = """For each numbered problem choose the most useful contract, or 0 if none fits.
Ignore titles. Output only seven numbers in problem order separated by spaces. No explanations."""


def study(ask=consult):
    cards = inventory()
    ids = ["ego", "synthesis", "freud", "it", "steampunk", "einstein"]
    problems = []
    for i, (goal, measurements, _) in enumerate(CASES, 1):
        try:
            reflection = diagnose({"goal": goal, "measurements": measurements}, ask)
        except (ValueError, TypeError) as exc:
            reflection = {"error": str(exc)}
        problems.append([goal, reflection.get("need", "")])
        yield {"case": i, "goal": goal, "observation": measurements, "reflection": reflection}
    for mode in ("anonymous", "named", "reversed", "misleading", "no diagnosis"):
        order = ids[::-1] if mode == "reversed" else ids
        menu = {}
        for i, k in enumerate(order):
            name = (
                cards[order[(i + 1) % len(ids)]]["name"]
                if mode == "misleading"
                else cards[k]["name"]
            )
            menu[str(i + 1)] = (name + " · " if mode in ("named", "misleading") else "") + cards[k][
                "contract"
            ]
        inputs = {
            "menu": menu,
            "problems": {
                str(i): p if mode != "no diagnosis" else p[0] for i, p in enumerate(problems, 1)
            },
        }
        raw = ask(PICK, encode(inputs), 80)
        tokens = raw.strip().replace(",", " ").split()
        valid = len(tokens) == len(CASES) and all(t in menu or t == "0" for t in tokens)
        choices = [order[int(t) - 1] if t != "0" else None for t in tokens] if valid else []
        yield {
            "mode": mode,
            "input": inputs,
            "raw": raw,
            "choices": choices,
            "valid": valid,
            "correct": sum(x == case[2] for x, case in zip(choices, CASES)) if valid else None,
        }


def individual(controls=False, check_order=False):
    """Keep the original diagnoses fixed. Test the actual receiver one request at a time."""
    from unittest.mock import patch

    from .catalog import catalog
    from .introspection import compare

    entries = catalog()
    path = Path(__file__).with_name("results") / "rediscovery.jsonl"
    records = [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines()]
    for row in records[: len(CASES)]:
        if controls and row["case"] not in (1, 2, 7):
            continue
        reflection = row["reflection"]
        if "need" not in reflection:
            yield {"case": row["case"], "stopped": "No usable diagnosis"}
            continue
        for mode in ("anonymous", "reversed") if controls else ("live shortlist",):
            try:
                if controls:
                    cards = inventory()
                    keys = ["ego", "einstein", "freud", "synthesis"]
                    if mode == "reversed":
                        keys.reverse()
                    menu = [{"name": "option", "contract": cards[k]["contract"]} for k in keys]
                    with patch("pandora.introspection.shortlist", return_value=menu):
                        decision = compare(entries, row["goal"], reflection, [])
                    choice = decision["candidate"]
                    decision["decoded"] = keys[menu.index(choice)] if choice else None
                else:
                    decision = compare(
                        entries, row["goal"], reflection, [], check_order=check_order
                    )
                yield {"case": row["case"], "mode": mode, "decision": decision}
            except (ValueError, TypeError) as exc:
                yield {"case": row["case"], "mode": mode, "error": str(exc)}


def retention():
    """Supply a prior nomination for a fixed replay, never a user backlog entry."""
    from .catalog import catalog
    from .introspection import compare

    entries = catalog()
    path = Path(__file__).with_name("results") / "first-selection.jsonl"
    previous = json.loads(path.read_text(encoding="utf-8-sig").splitlines()[1])["decision"]
    prior = {
        "id": 9,
        "state": "resolved",
        "goal": previous["search"]["goal"],
        "need": previous["search"]["gap"],
        "proposed": previous["candidate"]["name"],
    }
    new = "Find more folders in tree search hits"
    gap = {"need": "More folders on the first page", "evidence": "one folder in eight hits"}
    for label, memories in (("without", []), ("with", [prior])):
        try:
            yield {"memory": label, "decision": compare(entries, new, gap, memories)}
        except (ValueError, TypeError) as exc:
            yield {"memory": label, "error": str(exc)}


if __name__ == "__main__":
    for record in (
        retention()
        if "--retention" in sys.argv
        else individual("--controls" in sys.argv, "--check-order" in sys.argv)
        if "--individual" in sys.argv
        else study()
    ):
        print(json.dumps(record), flush=True)
