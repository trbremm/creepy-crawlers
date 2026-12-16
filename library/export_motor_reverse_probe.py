"""Export matched Python recordings for the reverse toy from a saved probe run."""

import argparse
import json
from pathlib import Path

import numpy as np

import motor_reverse_probe as probe


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raw", type=Path)
    args = parser.parse_args()
    data = json.loads(args.raw.read_text(encoding="utf-8"))
    rows = data["rows"]
    fixed = [row for row in rows if row["arm"] == "fixed"]
    # First eligible seed in each fixture, plus the first push stall for contrast.
    starts = [next(row for row in fixed if row["kind"] == kind
                   and (kind == "tight" or row["initial_stall"] == "turn"))
              for kind in probe.KINDS]
    starts.append(next(row for row in fixed if row["initial_stall"] == "push"))

    scenes = []
    for row in starts:
        kind, bug, seed = row["kind"], row["bug"], row["world_seed"]
        world, target = probe.rev.scene(kind, np.random.default_rng(seed), 12)
        runs = {}
        for original in rows:
            if original["world_seed"] != seed:
                continue
            arm = original["arm"]
            path = []
            replay = probe.episode(kind, bug, seed, arm, path)
            if replay != original:
                raise ValueError(f"Replay differs from raw results for {seed}, {arm}")
            runs[arm] = dict(path=path, eaten=replay["reached_food"], time=replay["elapsed_s"],
                             reverse=replay["reverse_s"], recovery=replay["recovery_s"],
                             bouts=len(replay["bouts"]))
        scenes.append(dict(kind=kind, bug=bug, seed=seed, tgt=target.tolist(),
                           posts=world.posts.tolist(), stall=row["initial_stall"],
                           release=row["release_s"], runs=runs))
    output = Path(__file__).resolve().parents[1] / "docs" / "reverse" / "motor.json"
    output.write_text(json.dumps(dict(source=args.raw.name, scenes=scenes),
                                 separators=(",", ":"), allow_nan=False) + "\n", encoding="utf-8")
    print(f"Verified and exported {sum(len(s['runs']) for s in scenes)} recordings to {output}")


if __name__ == "__main__":
    main()
