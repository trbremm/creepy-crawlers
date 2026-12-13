"""Compare attenuation schedules with identical product after row 13."""
import json
from math import prod
from pathlib import Path

from .pascal_constant import check, compare, report

SOURCE = Path(__file__).with_name("results") / "pascal_shared32.json"


def evaluate(schedules, reference):
    result = compare({k: [None]+v for k, v in schedules.items()}, factors=True)
    for name, group in result.items():
        group["multipliers"] = schedules[name]
        for label, rows in group["arms"].items():
            if name == "original":
                check(rows, reference["arms"][label])
            ratios = [after["input_gain"]/before["gain"]
                      for before, after in zip(rows[1:], rows[2:])]
            if max(abs(x-y) for x, y in zip(ratios, schedules[name], strict=True)) > 1e-12:
                raise ValueError("Applied schedule mismatch")
            if abs(prod(ratios)-prod(reference["multipliers"][1:])) > 1e-12:
                raise ValueError("Product mismatch")
    return result


def run():
    reference = json.loads(SOURCE.read_text())["none"]
    factors = reference["multipliers"][1:]
    mean = prod(factors)**(1/len(factors))
    return evaluate(dict(original=factors, fixed=[mean]*19, reverse=factors[::-1]), reference)


if __name__ == "__main__":
    report(run())
