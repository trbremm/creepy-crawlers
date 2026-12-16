import json

from .cases import SPLITS, generate
from .live import session, trial

MODES = ("A", "B", "C", "D", "raw", "exact", "duplicate", "shared", "C+", "D+")


def collect(out, limit=None, splits=SPLITS):
    with session(out) as call, (out / "rows.jsonl").open("x") as log:
        for split in splits:
            for case in generate(split, limit):
                for mode in MODES:
                    row = trial(case, mode, call)
                    print(json.dumps(row), file=log, flush=True)
                print(case["id"], flush=True)
