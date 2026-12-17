"""Measure card transport separately from inherited sharing of report contacts."""
import json
from pathlib import Path
import zlib

from mendel import cajal, turing
from . import turing_school as bench

GOAL = "what happens if we run a compression algorhtm in a genome?"


def trial(seed, codec):
    run = bench.school(seed, codec)
    raw = json.dumps(run["genome"], sort_keys=True, separators=(",", ":")).encode()
    packed = zlib.compress(raw, 9)
    board = turing.grow(json.loads(zlib.decompress(packed)))
    if board != turing.grow(run["genome"]):
        raise ValueError("Board changed")
    if codec is None:
        original = json.loads((bench.SCHOOL / f"{seed}.json").read_bytes())
        if run != original:
            raise ValueError("Original school changed")
    gap = bench.case(8, 1, "gap", 1)
    reverse = dict(gap, missing=0, residual=8)
    # Force neither socket. Record whether the probe actually reached the fault.
    tests = [gap, reverse, bench.case(8, 1, "cap", 1), bench.case(8, 1, "clear", 1)]
    out, = bench.worker(board, [dict(saved=run["state"], trials=tests)])
    return dict(genome=run["genome"], state=run["state"], restart=run["restart"],
                card_bytes=len(raw), packed_bytes=len(packed), scores=run["scores"],
                reports=out["rows"], exam_digest=run["exam_digest"])


def study(request, folder, replay=False):
    if request != GOAL:
        raise ValueError("Different compression request")
    folder = Path(folder)
    if not replay:
        folder.mkdir(parents=True, exist_ok=False)

    def record(name, data):
        path = folder / (name+".json")
        if replay:
            if cajal.canonical(json.loads(path.read_bytes())) != cajal.canonical(data):
                raise ValueError("Replay mismatch "+name)
        else:
            path.write_text(json.dumps(data, indent=2, allow_nan=False)+"\n", encoding="utf8")

    record("request", dict(operation="pandora/turing_compression.py", request=request,
                           body="Lab", seeds=bench.SEEDS, hardware=False))
    scores = {}
    for seed in bench.SEEDS:
        for codec in (None, "count", "parity"):
            name = f"{seed}-{codec or 'ordered'}"
            data = trial(seed, codec)
            record(name, data)
            scores[name] = data["scores"]["live"]["correct"]
    record("scores", scores)
    return scores


def grow(request, folder):
    return study(request, folder)


def verify(folder):
    return study(GOAL, folder, True)
