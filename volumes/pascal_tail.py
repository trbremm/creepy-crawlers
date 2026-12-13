"""Track signed Pascal responses beyond first arrival with aligned quiet histories."""
import argparse
import json
from math import fsum

from .pascal_director import one_relay, replay
from .pascal_matched import quiet_chain, SIGNS
from .pascal_two import read


def carry(runner, quiet, factors, start, expected):
    # Traces store excursions beginning at each row's first possible arrival.
    row = start
    for n in range(13, 33):
        zero = [0.]*len(row[0])
        padded = [zero, *row, zero]
        base = quiet[n-1]
        tick = len(base)-len(zero)
        multiplier = factors[n-13] or 1.
        children = []
        for left, right in zip(padded, padded[1:]):
            drive = base[:tick]+[b+(x*multiplier+y*multiplier)/2
                                 for b, x, y in zip(base[tick:], left, right, strict=True)]
            out = replay(runner, drive)
            if out[:tick+1] != quiet[n][:tick+1]:
                raise ValueError("Nonzero response before arrival")
            children.append([a-b for a, b in zip(out[tick+1:], quiet[n][tick+1:], strict=True)])
        row = children
        if max(abs(a[0]-b) for a, b in zip(row, expected[n-12], strict=True)) > 1e-10:
            raise ValueError(f"First arrival mismatch at {n}")
    return list(map(list, zip(*row)))


def analyze(traces):
    diff = [[(a-b)/2 for a, b in zip(x, y, strict=True)]
            for x, y in zip(traces["positive"], traces["negative"], strict=True)]
    mass = [fsum(map(abs, x)) for x in diff]
    signed = [fsum(x) for x in diff]
    peak = mass.index(max(mass))
    return dict(mass=mass, signed=signed, peak=peak, tail=max(mass[-16:])/mass[peak])


def run(window):
    runner = one_relay()
    factors = read("shared")["none"]["multipliers"]
    exchange = read("exchange")
    result = {}
    for delay in (0, 8):
        quiet = quiet_chain(runner, 32, delay=delay+window)
        for key, source in exchange.items():
            old = source[f"0@{delay}"]
            traces = {}
            for sign in SIGNS:
                start = [[v]+[0.]*window for v in old[0][sign]]
                traces[sign] = carry(runner, quiet, factors, start, [r[sign] for r in old])
            stats = analyze(traces)
            peak = stats["peak"]
            print(key, delay, stats["mass"][0], peak, stats["mass"][peak],
                  stats["signed"][peak], stats["tail"], flush=True)
            result[f"{key}@{delay}"] = dict(traces=traces, quiet=quiet[32][-window-1:], **stats)
    return result


def main(run_case):
    parser = argparse.ArgumentParser()
    parser.add_argument("--window", type=int, default=96)
    parser.add_argument("--out")
    args = parser.parse_args()
    data = run_case(args.window)
    if args.out:
        with open(args.out, "x", encoding="utf-8") as file:
            json.dump(data, file, indent=1, allow_nan=False)


if __name__ == "__main__":
    main(run)
