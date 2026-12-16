"""Check the evidence boundary of a human-written Mirror review."""
import argparse
import json
from pathlib import Path

QUESTIONS = {
    "emergence": "What behavior depends on interaction? Remove or replace the join.",
    "self_similarity": "Which local operation and interface recur at another level?",
    "scale": "What survives growth with a fixed rule? Count time and resources.",
    "intelligence": "What distinction changes the receiver's choice? Who supplies it?",
}


def review(card, findings):
    def field(obj, key):
        value = obj.get(key) if isinstance(obj, dict) else None
        return value.strip() if isinstance(value, str) else ""

    blocked = False
    for name in ("claim", "supplied", "next"):
        value = field(card, name)
        print(f"{name} | {value or 'MISSING'}")
        if not value:
            blocked = True
    for axis, question in QUESTIONS.items():
        row = card.get(axis) if isinstance(card, dict) else None
        status = field(row, "status")
        reason = field(row, "reason")
        source = field(row, "finding")
        if status not in ("supported", "open", "refuted") or not reason:
            status = "incomplete"
        elif (source or status != "open") and source not in findings:
            status = "missing or stale evidence"
        if status != "supported":
            blocked = True
        print(f"{axis} | {status} | {reason or question} [{source or 'no finding'}]")
    print("HOLD full claim" if blocked else "Review complete within stated scope")
    return int(blocked)


if __name__ == "__main__":
    from spawn.director import survey

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("card", type=Path, nargs="?", default=Path(__file__).with_name("fractal.json"))
    args = parser.parse_args()
    book = survey("creepy-crawlers")
    raise SystemExit(review(json.loads(args.card.read_text(encoding="utf-8-sig")),
                            {item["id"] for item in book["findings"]}))
