"""Paired replay on one catalog snapshot. Optional cumulative microjoule counter."""
import argparse
import json
from pathlib import Path
from statistics import median
from time import perf_counter_ns

from .catalog import catalog, reply
from .steampunk import SearchIndex


def measure(entries, messages, enabled, meter):
    before = int(meter.read_text()) if meter else None
    start = perf_counter_ns()
    if enabled:
        entries.search_index = SearchIndex(entries)
    answers = []
    previous = []
    try:
        for message in messages:
            answer, previous = reply(entries, message, previous)
            answers.append((answer, previous))
    finally:
        if enabled:
            del entries.search_index
    reading = {"ms": (perf_counter_ns() - start) / 1e6}
    if meter:
        change = int(meter.read_text()) - before
        if change <= 0:
            raise ValueError("Counter stalled or wrapped. Use a higher resolution or shorter run.")
        reading["joules"] = change / 1e6
    return reading, answers


def compare(entries, messages, meter=None):
    pairs = []
    for i in range(5):
        pair = {}
        expected = None
        for enabled in ([False, True] if i % 2 == 0 else [True, False]):
            reading, answers = measure(entries, messages, enabled, meter)
            if expected is not None and answers != expected:
                raise ValueError("Pandora replies changed")
            expected = answers
            pair["indexed" if enabled else "ordinary"] = reading
        pairs.append(pair)
    medians = {mode: median(p[mode]["ms"] for p in pairs) for mode in pairs[0]}
    result = dict(questions=len(messages), pairs=pairs, median_ms=medians,
                  break_even_power_ratio=medians["ordinary"] / medians["indexed"])
    if meter:
        result["median_joules_per_answer"] = {
            mode: median(p[mode]["joules"] for p in pairs) / len(messages)
            for mode in pairs[0]}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--energy-uj", type=Path, help="readable cumulative microjoule counter")
    args = parser.parse_args()
    entries = catalog()
    cycle = [f"find {term} scripts" for term in "fly tree router volume check arm".split()]
    for message in cycle:
        reply(entries, message)
    print(json.dumps(dict(entries=len(entries), cycle=cycle,
                          meter=str(args.energy_uj) if args.energy_uj else None,
                          single=compare(entries, cycle[:1]),
                          sustained=compare(entries, cycle * 16, args.energy_uj)), indent=2))


if __name__ == "__main__":
    main()
