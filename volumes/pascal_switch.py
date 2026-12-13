"""Test an equal-product switch chosen by worst cumulative product error."""
import argparse
import json

from .pascal_fresh import evaluate, inputs, one_relay, quiet_chain
from .pascal_two import candidate, read
from .pascal_transient import score, summarize, linear


def run(split):
    runner = one_relay()
    quiet = quiet_chain(runner, 32)
    ref = read("shared")["none"]["multipliers"]
    cut = min(range(1, 19), key=lambda i: max(map(abs, linear(candidate(ref, i), ref))))
    factors = candidate(ref, cut)
    print("Switch", cut, factors[1], factors[-1], flush=True)
    if split == "reviewed":
        records = {k: v for name in ("known", "reserved")
                   for k, v in read("two_"+name)["cases"].items()}
    else:
        records = {"0.03125": None, "0.375": None}
    cases = {}
    for key, old in records.items():
        raw = old["raw"] if old else inputs(runner, float(key))
        ref_rows = old["schedules"]["reference"] if old else None
        case = evaluate(runner, quiet, raw, raw["none"]["gain"], candidate=factors,
                        label_name="switch", saved_reference=ref_rows)
        case["scores"] = score(case, "switch")
        summarize(key, case["scores"])
        cases[key] = case
    return dict(multipliers=factors, cases=cases)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("split", choices=("reviewed", "fresh"))
    parser.add_argument("--out")
    args = parser.parse_args()
    data = run(args.split)
    if args.out:
        with open(args.out, "x", encoding="utf-8") as file:
            json.dump(data, file, indent=1, allow_nan=False)
