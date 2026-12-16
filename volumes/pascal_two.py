"""Compare two shared factors with the original 19 on known and reserved pulses."""
import argparse
import json
from math import prod

from .pascal_fresh import SOURCE, inputs, evaluate, one_relay, quiet_chain
from .pascal_matched import check

AMPLITUDES = {"known": (1/64, .5, .75, 1.), "reserved": (1/256, 1/8, 5/8)}


def read(name):
    return json.loads(SOURCE.with_name(f"pascal_{name}32.json").read_text())


def candidate(reference, cut=9):
    factors = [None]
    for part in (reference[1:1+cut], reference[1+cut:]):
        mean = prod(part)**(1/len(part))
        if abs(mean**len(part)-prod(part)) > 1e-12:
            raise ValueError("Block product mismatch")
        factors.extend([mean]*len(part))
    return factors


def run(split, reverse=False):
    shared = read("shared")["none"]
    factors = candidate(shared["multipliers"])
    known = {}
    if reverse:
        factors[1:] = factors[:0:-1]
        forward = read("two_"+split)
        known.update({float(k): v["schedules"]["reference"]
                      for k, v in forward["cases"].items()})
    if split == "known":
        known[1/64] = read("weak")["natural"]["schedules"]["reference"]
        known.update({float(k): v["schedules"]["reference"] for k, v in read("fresh").items()})
        known[1.] = shared
    runner = one_relay()
    quiet = quiet_chain(runner, 32)
    result = {}
    for amp in AMPLITUDES[split]:
        raw = inputs(runner, amp)
        case = evaluate(runner, quiet, raw, raw["none"]["gain"],
                        candidate=factors, label_name="reverse" if reverse else "two")
        if amp in known:
            for label, rows in case["schedules"]["reference"]["arms"].items():
                check(rows, known[amp]["arms"][label])
        result[str(amp)] = case
        print(amp, case["differences"], case["failures"], flush=True)
    return dict(multipliers=factors, cases=result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=AMPLITUDES)
    parser.add_argument("--out")
    parser.add_argument("--reverse", action="store_true")
    args = parser.parse_args()
    data = run(args.split, args.reverse)
    if args.out:
        with open(args.out, "x", encoding="utf-8") as file:
            json.dump(data, file, indent=1, allow_nan=False)
