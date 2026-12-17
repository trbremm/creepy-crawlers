"""Summarize two fresh Lumen visits without publishing checkpoints."""
import argparse
import json
from pathlib import Path


def summarize(folder):
    report = json.loads((folder/"report.json").read_bytes())
    state = json.loads((folder/"sleep-6.json").read_bytes())
    memory = state["prior"]["memory"]
    rows = report["rooms"]
    wake, control = report["wake"], report["withoutLastRest"]
    changes = [i for i, (a, b) in enumerate(zip(wake["commands"], control["commands"]))
               if a[0] != b[0] or (a[1]-b[1]) % 360]
    assert len(rows) == 6 and report["restart"] and state["prior"]["tick"] == 1080
    assert len(wake["commands"]) == len(control["commands"]) == 180
    assert all(r["lossChanged"] for r in rows)

    def brief(row):
        return {k:v for k,v in row.items() if k != "commands"}

    return dict(seed=report["seed"], source=report["source"], rooms=list(map(brief, rows)),
                distance=sum(r["distance"] for r in rows),
                replayedTicks=len({t for r in rows for t in r["replayed"]}),
                lightSamples=sum(c["count"][0] for c in memory["inquiry"]["sites"].values()),
                mapRests=memory["alignment"]["rests"], wake=brief(wake),
                noFinalRest=brief(control), firstChange=changes[0] if changes else None,
                changed=len(changes), restart=report["restart"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("planar", type=Path)
    parser.add_argument("level", type=Path)
    args = parser.parse_args()
    print(json.dumps(dict(planar=summarize(args.planar), level=summarize(args.level)), indent=2))
