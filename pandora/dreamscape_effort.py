"""Trace the single failed-effort write in Yin on saved still-floor starts."""
import json
from pathlib import Path
import sys
from mendel import partners
from .dreamscape_sleep import run


def study(folder):
    boards = {"yin": partners.yin()}
    rows = []
    for n in range(60, 481, 60):
        saved = json.loads((folder/f"save-{n:05}.json").read_bytes())
        row = run(boards, prior=saved["states"]["yin"], seed=saved["seed"]+n, index=n, yin=True)
        rows.append(dict(after=n, **row))
    return rows


if __name__ == "__main__":
    print(json.dumps(study(Path(sys.argv[1])), indent=2))
