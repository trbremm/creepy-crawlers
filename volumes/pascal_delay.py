"""Compare the frozen switch with its reference after a quiet input prefix."""
import argparse
import json

from .pascal_fresh import inputs, evaluate, one_relay, quiet_chain
from .pascal_matched import check
from .pascal_transient import score, summarize
from .pascal_two import read


def run():
    startup = read("switch_fresh")
    factors = startup["multipliers"]
    runner = one_relay()
    results = {}
    for delay in (0, 8):
        quiet = quiet_chain(runner, 32, delay=delay)
        cases = {}
        for key, old in startup["cases"].items():
            raw = inputs(runner, float(key), delay=delay)
            case = evaluate(runner, quiet, raw, raw["none"]["gain"],
                            candidate=factors, label_name="switch")
            if not delay:
                for name, group in case["schedules"].items():
                    for label, rows in group["arms"].items():
                        check(rows, old["schedules"][name]["arms"][label])
            case["scores"] = score(case, "switch")
            summarize(f"{delay} ticks {key}", case["scores"])
            for label, rows in case["schedules"]["reference"]["arms"].items():
                orig = old["schedules"]["reference"]["arms"][label]
                print(label, "mass ratios at 12 and 32",
                      *(rows[i]["gain"]/orig[i]["gain"] for i in (0, -1)), flush=True)
            cases[key] = case
        results[str(delay)] = dict(quiet=quiet, cases=cases)
    return dict(multipliers=factors, runs=results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out")
    args = parser.parse_args()
    data = run()
    if args.out:
        with open(args.out, "x", encoding="utf-8") as file:
            json.dump(data, file, indent=1, allow_nan=False)
