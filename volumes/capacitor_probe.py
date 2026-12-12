"""Verify the capacitor descriptor against an independent rational recurrence."""

from datetime import datetime, timezone
from fractions import Fraction
from itertools import product
import json
from pathlib import Path
import random

from engine import execute


HERE = Path(__file__).resolve().parent
TICKS = 32


def step(old, current, drain, capacity, retain):
    leaked = old * (1 - retain)
    available = old + current - leaked
    bounded = max(0, min(capacity, available))
    spill = available - bounded
    released = bounded * Fraction(1, 2) if drain else 0
    charge = bounded - released
    assert old + current == charge + leaked + spill + released
    assert 0 <= charge <= capacity
    return charge, released, leaked, spill


def schedule(values, default):
    return {"default": default, "at": {str(tick): value for tick, value in enumerate(values)}}


def cases():
    for seed, link, capacity, retain in product((11, 29, 47), (0, 1), (1, 2), ("0", "3/4", "1")):
        rng = random.Random(seed)
        current = [Fraction(rng.randrange(-4, 9), 4) for _ in range(TICKS)]
        drain = [rng.random() < 0.3 for _ in range(TICKS)]
        second_drain = [rng.random() < 0.3 for _ in range(TICKS)]
        name = f"seed_{seed}_link_{link}_capacity_{capacity}_retain_{retain.replace('/', '_')}"
        yield {
            "name": name, "ticks": TICKS,
            "parameters": {"link": link, "capacity": capacity, "retain": retain},
            "inputs": {"current": schedule([str(x) for x in current], 0), "drain": schedule(drain, False),
                       "second_drain": schedule(second_drain, False)},
        }, current, drain, second_drain


def verify(run, case, current, drain, second_drain):
    params = case["parameters"]
    capacity, retain = Fraction(params["capacity"]), Fraction(params["retain"])
    linked = params["link"]
    first_charge = second_charge = last_release = Fraction()
    port_names = tuple(run["program"]["outputs"])
    for tick, (arrival, gate, second_gate, observed) in enumerate(zip(current, drain, second_drain, run["trace"], strict=True)):
        receipt = linked * last_release
        first = step(first_charge, arrival, gate, capacity, retain)
        second = step(second_charge, receipt, second_gate, capacity, retain)
        expected = dict(zip(("charge", "released", "leaked", "spill", "receipt", "second_charge",
                             "second_release", "second_leaked", "second_spill"),
                            (*first, receipt, *second), strict=True))
        for port, value in zip(port_names, observed, strict=True):
            assert Fraction(value) == expected[port], (case["name"], tick, port, value, expected[port])
        first_charge, last_release = first[:2]
        second_charge = second[0]
        if not linked:
            assert second_charge == 0


def main():
    descriptor = json.loads((HERE / "examples" / "capacitor.json").read_text())
    matrix = list(cases())
    fixed_count = len(descriptor["cases"])
    descriptor["cases"].extend(case for case, *_ in matrix)
    result = execute(descriptor)
    for run, args in zip(result["runs"][fixed_count:], matrix, strict=True):
        verify(run, *args)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    path = HERE / "results" / f"capacitor_{stamp}.json"
    with path.open("x", encoding="utf-8") as file:
        json.dump(result, file, separators=(",", ":"), allow_nan=False)
        file.write("\n")
    print(f"{fixed_count} fixed cases, {len(matrix)} seeded cases, {len(matrix) * TICKS * 2} store-ticks passed")
    print(path)


if __name__ == "__main__":
    main()
