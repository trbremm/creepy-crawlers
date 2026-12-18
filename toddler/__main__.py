"""Ask one question that distinguishes rival explanations."""
import argparse
import json
from pathlib import Path
import sys

from . import answer, ask, demo


def configure(parser):
    parser.add_argument("problem", type=Path, nargs="?", help="JSON file (default Genesis)")
    parser.add_argument("--answer", action="append", default=[], help="reply to the next question, repeatable")
    parser.add_argument("--budget", type=int, help="override initial plan budget in whole units")
    parser.add_argument("--json", action="store_true", help="print the decision as JSON")


def run(args):
    try:
        problem = demo() if args.problem is None else json.loads(args.problem.read_text(encoding="utf-8-sig"))
        if args.budget is not None:
            if not isinstance(problem, dict):
                raise ValueError("Expected a JSON object.")
            problem["budget"] = args.budget
        for value in args.answer:
            problem = answer(problem, value)
        result = ask(problem)
    except (OSError, ValueError) as error:
        print(f"Toddler could not use this evidence. {error}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(result["question"] or result["status"])
        for name, value in result["predictions"].items():
            print(f"  {name} predicts {value}")
        if result["remaining"]:
            print("Remaining candidates: " + ", ".join(result["remaining"]))
        print(result["reason"])
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    configure(parser)
    return run(parser.parse_args(argv))


if __name__ == "__main__":
    raise SystemExit(main())
