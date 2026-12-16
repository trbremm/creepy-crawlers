"""Mendel's reader for the kraken genome (kraken/genome.json). Declarative data only, no controller code.

read(genome)      -> the genome, or ValueError: unknown keys, executable text, an embedded answer (a typed funnel sign),
                     action sequences, numbers outside their range
say_back(genome)  -> the genome said back in words, to hold against the card's sentence (L140: form is not meaning)
regrow(genome)    -> regrow the mantle's pulse ring from its request with volumes/genome.py and compare it, node for node,
                     with the grown artifact the genome points to
vary(genome, path, value) -> a child that differs in one field, read again
"""
import copy
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIELDS = {   # path -> (type, check); a field not named here is refused
    "format": (str, lambda v: v == "kraken-genome"), "version": (int, lambda v: v == 1),
    "written_by": (str, None), "note": (str, None), "body_card": (str, None), "shape": (str, None),
    "beat.request": (str, lambda v: re.fullmatch(r"Flash every ([4-9]|1[0-6]) ticks\.?", v)), "beat.grown": (str, None), "beat.note": (str, None),
    "sight.mix": (str, None), "sight.note": (str, None),
    "grip.cord": (str, lambda v: v in ("relay_avg_s3",)), "grip.fetch": (str, lambda v: v in ("elbow", "coil")),
    "grip.fold_rad": (float, lambda v: 0 < v <= 1.0), "grip.curl_rad": (float, lambda v: 0 < v <= 1.0), "grip.note": (str, None),
    "jet.newtons": (float, lambda v: 0 < v <= 60), "jet.rest": (float, lambda v: 0 <= v <= 1), "jet.note": (str, None),
    "funnel.max_rad": (float, lambda v: 0 < v <= 1.5), "funnel.sign": (type(None), None), "funnel.size": (type(None), None),
    "funnel.trial.ticks": (int, lambda v: 16 <= v <= 256 and v % 2 == 0), "funnel.trial.note": (str, None),
    "funnel.want_rate": (float, lambda v: 0 < v <= 5), "funnel.note": (str, None),
    "energy.start": (float, lambda v: 0 < v <= 1), "energy.basal_per_s": (float, lambda v: 0 <= v < 0.1),
    "energy.jet_per_Ns": (float, lambda v: 0 <= v < 0.01), "energy.shrimp": (float, lambda v: 0 < v <= 1), "energy.note": (str, None),
    "fan": (str, lambda v: v in ("beat", "open", "shut", "pounce")),
    "eat_radius_m": (float, lambda v: 0 < v <= 1), "touch_m": (float, lambda v: 0 < v <= 0.5),
}
CODE = re.compile(r"(=>|\bfunction\b|\blambda\b|\bimport\b|\beval\b|\bexec\b|\breturn\b|;\s*\w+\s*\()")


def flat(x, p=""):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from flat(v, f"{p}.{k}" if p else k)
    elif isinstance(x, list):
        yield p, x
    else:
        yield p, x


def read(genome):
    seen = dict(flat(genome))
    for path, value in seen.items():
        if path not in FIELDS:
            raise ValueError(f"not a word of the kraken genome: {path}")
        kind, ok = FIELDS[path]
        if kind is float and type(value) is int:
            value = float(value)
        if not isinstance(value, kind) or isinstance(value, bool) != (kind is bool):
            raise ValueError(f"{path}: expected {kind.__name__}, got {type(value).__name__}")
        if path == "funnel.sign" and value is not None:
            raise ValueError("funnel.sign is an answer the body must measure, not a genome field (L163)")
        if isinstance(value, str) and path not in ("beat.request",) and CODE.search(value):
            raise ValueError(f"{path}: executable text is refused")
        if ok and not ok(value):
            raise ValueError(f"{path}: {value!r} is outside what the reader accepts")
    for need in ("beat.request", "beat.grown", "grip.cord", "funnel.trial.ticks", "funnel.want_rate", "jet.newtons"):
        if need not in seen:
            raise ValueError(f"missing: {need}")
    return genome


def say_back(genome):
    g = read(genome)
    n = int(re.search(r"\d+", g["beat"]["request"])[0])
    fetch = {"elbow": "folds the holding arm at the elbow where a root cord and a grip cord meet",
             "coil": "curls the whole holding arm"}[g["grip"].get("fetch", "elbow")]
    return (f"A mantle that squeezes every {n} ticks on a grown ring, pushing {g['jet']['newtons']:g} N out of a funnel "
            f"it learns to aim in its first {g['funnel']['trial']['ticks']} ticks; eyes that steer it; suckers that hold "
            f"what the skin touches; an arm that {fetch}.")


def regrow(genome):
    g = read(genome)
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp)/"clock"
        subprocess.run([sys.executable, "-B", "-m", "volumes", "grow", g["beat"]["request"], "--out", str(out)],
                       cwd=ROOT, check=True, capture_output=True)
        fresh = json.loads((out/"descriptor.json").read_text(encoding="utf-8"))
    kept = json.loads((ROOT/g["beat"]["grown"]/"descriptor.json").read_text(encoding="utf-8"))
    same = fresh == kept
    return dict(same=same, cells=len([k for k in kept["modules"]["ring"]["nodes"] if re.fullmatch(r"c\d+", k)]))


def vary(genome, path, value):
    child = copy.deepcopy(read(genome))
    *head, last = path.split(".")
    node = child
    for k in head:
        node = node[k]
    node[last] = value
    return read(child)


if __name__ == "__main__":
    g = json.loads((ROOT/"kraken/genome.json").read_text(encoding="utf-8"))
    print(say_back(g)); print(regrow(g))
