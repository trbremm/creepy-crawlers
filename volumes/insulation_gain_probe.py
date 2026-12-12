"""Measure exact small-signal gains for one-way and mutual leakage."""

from datetime import datetime, timezone
from fractions import Fraction
import json
from pathlib import Path


GAIN = Fraction(9, 8)
LEAKS = tuple(Fraction(x) for x in ("0", "1/20", "1/18", "1/10", "1/9", "1/5"))


def probe(leak):
    retained = 1 - leak
    sink = Fraction(1)
    shared = (Fraction(1), Fraction(1))
    contrast = (Fraction(1), Fraction(-1))
    samples = [[sink, shared[0], contrast[0]]]
    for _ in range(12):
        sink = GAIN * retained * sink
        shared, contrast = (
            (GAIN * (retained * a + leak * b), GAIN * (leak * a + retained * b))
            for a, b in (shared, contrast)
        )
        samples.append([sink, shared[0], contrast[0]])
    expected = [GAIN * retained, GAIN, GAIN * (1 - 2 * leak)]
    for previous, current in zip(samples, samples[1:]):
        assert [x / y for x, y in zip(current, previous)] == expected
    return dict(leak=str(leak), measured=[str(x) for x in expected],
                samples=[[str(x) for x in row] for row in samples])


def main():
    rows = [probe(leak) for leak in LEAKS]
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    destination = Path(__file__).with_name("results") / f"insulation_gain_{stamp}.json"
    with destination.open("x", encoding="utf-8") as file:
        json.dump(dict(readouts=["sink", "shared", "contrast"], rows=rows), file, separators=(",", ":"))
        file.write("\n")
    print(destination)


if __name__ == "__main__":
    main()
