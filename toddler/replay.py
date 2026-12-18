"""Replay archived Genesis predictions. Only the two familiar picks enter ask()."""
import gzip
import json
from pathlib import Path
import subprocess

from . import ask

SOURCE = "0153bc94fe51291133d9a3d4065cb18f0d57819c"


def features(event, sign=1):
    return {"start": str(event["start"]),
            "direction": "clockwise" if sign * event["direction"] == 1 else "anticlockwise"}


def replay():
    total = matched = tied = 0
    for seed in (11, 29, 47):
        blob = subprocess.check_output(
            ["git", "show", f"{SOURCE}:genesis/results/{seed}.json.gz"],
            cwd=Path(__file__).resolve().parents[1])
        record = json.loads(gzip.decompress(blob))
        events = record["exam"]
        for world in record["worlds"].values():
            picks = world["arms"]["intact"]["picks"]
            reversed_arc = world["controls"]["long_arc"]["exam"]
            for cue in sorted({event["cue"] for event in events}):
                indices = [i for i, event in enumerate(events) if event["cue"] == cue]
                cases = [{"when": features(events[i]), "answer": str(picks[i])}
                         for i in indices]
                proposal = ask({"target": "the mark's endpoint", "cases": cases})
                total += 1
                # The original long-arc control reversed direction at fixed start.
                for i in indices:
                    if features(events[i], -1) == proposal["probe"]:
                        matched += 1
                        a, b = reversed_arc[i]["loads"]
                        tied += int(a == b and a > 0 and reversed_arc[i]["pick"] is None)
                        break
    return dict(cue_pairs=total, reversed_probes=matched, tied_picks=tied)


if __name__ == "__main__":
    print(json.dumps(replay()))
