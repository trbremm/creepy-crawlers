"""Export the matched high- and low-need recordings for the BOLT senses page."""

import argparse
import gzip
import json
from pathlib import Path


def trace(frames):
    return [
        [round(row["urgeToChange"], 3), row["applied"], round(row["clearance"] * 1000)]
        for row in frames
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with gzip.open(args.archive, "rt", encoding="utf-8") as source:
        archive = json.load(source)

    cases = []
    for pair in archive["cases"]:
        trial = pair["straight"]
        start = trial["fork"] - 4
        scene, runs = trial["scene"], trial["runs"]
        cases.append({
            "floor": scene["floor"],
            "power": scene["power"],
            "firstTick": start - trial["fork"],
            "traces": [trace(runs[arm]["frames"][start:]) for arm in ("active", "lowNeed")],
        })

    with args.output.open("w", encoding="utf-8", newline="\n") as output:
        output.write('{"tickMs":' + str(round(archive["dt"] * 1000)) + ',"cases":[\n')
        output.write(',\n'.join(json.dumps(case, separators=(",", ":")) for case in cases))
        output.write('\n]}\n')


if __name__ == "__main__":
    main()
