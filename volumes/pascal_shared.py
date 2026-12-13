"""Replay a common gain schedule across both incoming profiles."""
import json
from pathlib import Path

from .pascal_constant import TARGET, check, compare, report


def run():
    source = Path(__file__).with_name("results") / "pascal_constant32.json"
    reference = json.loads(source.read_text())["constant"]["arms"]
    schedules = {label: [None]+[TARGET/r["gain"] for r in rows[1:-1]]
                 for label, rows in reference.items()}
    result = compare(schedules, factors=True)
    for label, group in result.items():
        check(group["arms"][label], reference[label])
        group["multipliers"] = schedules[label]
        for rows in group["arms"].values():
            for i, factor in enumerate(schedules[label][1:], start=1):
                if abs(rows[i+1]["input_gain"]/rows[i]["gain"]-factor) > 1e-12:
                    raise ValueError(f"Different multiplier after row {i+12}")
    return result


if __name__ == "__main__":
    report(run())
