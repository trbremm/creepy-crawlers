"""Replay archived Genesis predictions. Only the two familiar picks enter ask()."""
import gzip
import json
from pathlib import Path
from hashlib import sha256

from . import ask

SOURCE = "0153bc94fe51291133d9a3d4065cb18f0d57819c"


# Pinned to SOURCE, including in an export without Git history.
DIGESTS = {
    "genesis/results/11.json.gz": "e600e8fc4ed141dbfa87aa7eeb254b55cbde2cc2ec17352aea3e0e61dd9e32ff",
    "genesis/results/29.json.gz": "d3c1b47df475e67d301612dc60d351873aacf76d3297e9feeed84828a6b7b33c",
    "genesis/results/47.json.gz": "a0724741c1f907b8db60fc8567d632541c0811ec41e91d34c221fc9d395a4231",
    "genesis/night/11.json.gz": "f7d3265aca310efcc557a7e65aa1dca9f73dd80e47abd50f45f71d812e5fdb6b",
    "genesis/night/29.json.gz": "db61fb5a2b9dfd2b39537437d1cebff3a389ad6e5ba0024aacb595e0c3a0b1ac",
    "genesis/night/47.json.gz": "ededb82f21c3d490551fb02cfb85189591a2d2a362431f3c333d078f0e68d69b",
}


def archive(name, seed):
    key = f"genesis/{name}/{seed}.json.gz"
    expected = DIGESTS[key]
    blob = (Path(__file__).resolve().parents[1]/key).read_bytes()
    if sha256(blob).hexdigest() != expected:
        raise ValueError(f"Changed archive {key} from {SOURCE}")
    return json.loads(gzip.decompress(blob))


def features(event, sign=1):
    return {"start": str(event["start"]),
            "direction": "clockwise" if sign * event["direction"] == 1 else "anticlockwise"}


def replay():
    total = matched = tied = 0
    for seed in (11, 29, 47):
        record = archive("results", seed)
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
