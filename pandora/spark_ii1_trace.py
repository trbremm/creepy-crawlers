"""Replay the private shoebox measurements through isolated map layers."""
import json
from pathlib import Path
import sys
from .spark_ii1 import run, gene


def replay(folder):
    with (folder/"window-01.jsonl").open(encoding="utf-8") as src:
        packets = [{"p": row["sample"]} for row in map(json.loads, src) if row["event"] == "frame"]
    if len(packets) <= 96:
        raise ValueError("Need a training interval and 96 future frames")
    return run(gene.grow(gene.write()), packets=packets)


if __name__ == "__main__":
    print(json.dumps(replay(Path(sys.argv[1])), indent=2))
