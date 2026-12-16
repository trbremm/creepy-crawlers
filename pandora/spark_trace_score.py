"""Score recorded adaptive forecasts against shorter recall on the same inputs."""
import json
import subprocess
import sys
from pathlib import Path

from mendel.spark_adaptive import grow, write

REPLAY = """
import {recall} from './volumes/spark_adaptive.mjs';
import fs from 'node:fs';
const [board, samples] = JSON.parse(fs.readFileSync(0,'utf8'));
const sheet = recall(board);
console.log(JSON.stringify(samples.map(p => sheet.sense(p,{shortOnly:true}).forecast)));
"""


def compare(path):
    with path.open(encoding="utf-8") as src:
        frames = [r for r in map(json.loads, src) if r["event"] == "frame"]
    board = grow(write())
    g = board["delay"]
    samples = [x["sample"] for x in frames]
    short = json.loads(subprocess.check_output(
        ["node", "--input-type=module", "-e", REPLAY],
        input=json.dumps([board, samples]).encode()))

    def inputs(p):
        for name, scales in g["ports"]:
            values = [p.get("light")] if name == "light" else p["ports"].get(name)
            for j, unit in enumerate(scales):
                yield (None if not values else values[j]), unit, name

    total = [0.] * g["width"]
    count = [0] * g["width"]
    errors = [0.] * 3
    scored = 0
    for frame, forecast, following in zip(frames, short, samples[1:]):
        pairs = zip(inputs(frame["sample"]), inputs(following))
        for i, ((u, unit, name), (v, _, _)) in enumerate(pairs):
            if u is None or v is None or name == "applied_roll":
                continue
            delta = (v - u) / unit
            for k in (2*i, 2*i+1):
                active = abs(delta) > g["threshold"] and (delta < 0) == (k % 2)
                y = min(1., abs(delta)) if active else 0.
                if count[k]:
                    predictions = frame["intent"]["forecast"][k], total[k]/count[k], forecast[k]
                    for j, pred in enumerate(predictions):
                        errors[j] += (y - pred)**2
                    scored += 1
                count[k] += 1
                total[k] += y
    return scored, [round(e/scored, 8) for e in errors]


if __name__ == "__main__":
    print("Fresh sheet only. Count and MSE (live, running mean, short)")
    print(compare(Path(sys.argv[1])))
