"""Cross signed row 12 excursions with quiet histories downstream."""
import argparse
import json
from itertools import product

from .pascal_constant import controlled, check, one_relay
from .pascal_two import read


def run():
    source = read("delay")["runs"]
    factors = read("shared")["none"]["multipliers"]
    runner = one_relay()
    result = {}
    for amplitude in source["0"]["cases"]:
        old = {delay: record["cases"][amplitude]["schedules"]["reference"]["arms"]["none"]
               for delay, record in source.items()}
        arms = {}
        for pulse, history in product(("0", "8"), repeat=2):
            rows = controlled(runner, source[history]["quiet"], old[pulse][0],
                              factors, factors=True)
            if pulse == history:
                check(rows, old[pulse])
            arms[pulse+"@"+history] = rows
            print(amplitude, pulse, history, rows[-1]["gain"],
                  rows[-1]["gain"]/old[history][-1]["gain"], flush=True)
        result[amplitude] = arms
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out")
    args = parser.parse_args()
    data = run()
    if args.out:
        with open(args.out, "x", encoding="utf-8") as file:
            json.dump(data, file, indent=1, allow_nan=False)
