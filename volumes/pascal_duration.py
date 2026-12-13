"""Keep selected row 12 alternating lags and exchange trials on the remaining odd ticks."""
import argparse
import json
from math import fsum
from .pascal_phase import SIGNS, one_relay, quiet_chain, read, analyze, late, transport, verify


def probe(key, old, swapped, expected, runner, quiet, factors, keep):
    incoming = {s: [row if t in keep else swapped["incoming"][s][t]
                    for t, row in enumerate(old["incoming"][s])] for s in SIGNS}
    for t, (a, b) in enumerate(zip(incoming["positive"], incoming["negative"], strict=True)):
        p, m = [old["incoming"][s][t] for s in SIGNS]
        if any(x+y != u+v or abs(x-y) != abs(u-v)
               for x,y,u,v in zip(a,b,p,m,strict=True)):
            raise ValueError("Input magnitude or mean changed")
    traces = {s: transport(runner, quiet, factors, incoming[s], expected, s) for s in SIGNS}
    for control in (old, swapped):
        for s in SIGNS:
            for i, row in enumerate(incoming[s]):
                if row != control["incoming"][s][i]:
                    break
                if traces[s][i] != control["traces"][s][i]:
                    raise ValueError("Causal prefix mismatch")
    item = dict(keep=sorted(keep), traces=traces, **analyze(traces))
    verify(item)
    t, peak, alt = late(item)
    _, base, original_alt = late(old)
    item.update(late_lag=t, retained=peak/base, alternating=alt/original_alt,
                kept_odd_mass=fsum(old["incoming"]["negative"][i][j]/2
                                -old["incoming"]["positive"][i][j]/2
                                for i in keep if i%2 for j in range(13)))
    print(key, t, item["retained"], item["alternating"], item["kept_odd_mass"],
          item["tail"], flush=True)
    return item


def run(intervals):
    runner = one_relay()
    quiet = quiet_chain(runner, 32, delay=392)
    factors = read("shared")["none"]["multipliers"]
    reference, swapped = read("natural384_"), read("phase")
    results = {}
    for k, case in read("delay")["runs"]["8"]["cases"].items():
        old = reference[k+"@8"]
        if old["quiet"] != quiet[32][40:]:
            raise ValueError("Baseline mismatch")
        expected = case["schedules"]["reference"]["arms"]["none"]
        results[k] = {label: probe(k+" "+label, old, swapped[k], expected, runner, quiet,
                                   factors, keep) for label, keep in intervals.items()}
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out")
    parser.add_argument("--suffix", action="store_true")
    args = parser.parse_args()
    intervals = ({"late8": range(96,104), "suffix": range(96,385)}
                 if args.suffix else {str(n): range(n) for n in (8,32,96)})
    result = run(intervals)
    if args.out:
        with open(args.out, "x", encoding="utf-8") as file:
            json.dump(result, file, indent=1, allow_nan=False)
