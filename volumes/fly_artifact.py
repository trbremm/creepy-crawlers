"""Frozen seed-1, 1x fly artifact and its CPU replay entry point."""

import hashlib
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from .engine import keys, require
from .field_board import compile_board
from .fly_full_runner import full_runner_source


KIND = "trained-fly"
ATOL = 1e-12
WEIGHT_SHA256 = "ce4c04cff176cfa42dd2e75e5f7f9eecbe142c4941739c6fe76bc5eee765b265"
HERE = Path(__file__).resolve().parent


def check_weights(part, declared):
    data = json.dumps(part, sort_keys=True, separators=(",", ":"), allow_nan=False)
    actual = hashlib.sha256(data.encode("utf-8")).hexdigest()
    require(declared == WEIGHT_SHA256,
            f"Wrong trained weight identity: expected {WEIGHT_SHA256}, declared {declared!r}")
    require(actual == declared,
            f"Trained weight identity mismatch: expected {declared}, observed {actual}")


def build_fly(descriptor):
    board = compile_board(descriptor)
    check_weights(board["part"], WEIGHT_SHA256)
    case = json.loads((HERE / "boards" / "fly-frozen-replay.json").read_text(encoding="utf-8"))
    case["program"] = board["program"]
    return dict(kind=KIND, part=board["part"], weight_sha256=WEIGHT_SHA256, atol=ATOL, cases=[case])


def verify_fly(artifact, load_program):
    keys(artifact, ("format", "version", "kind", "part", "weight_sha256", "atol", "cases"))
    part = artifact["part"]
    check_weights(part, artifact["weight_sha256"])
    atol = artifact["atol"]
    require(type(atol) in (float, int) and 0 <= atol <= ATOL,
            f"Invalid fly absolute tolerance {atol!r}. Expected a number from 0 to {ATOL:g}.")
    cases = artifact["cases"]
    require(isinstance(cases, list) and len(cases) == 1, "The frozen fly artifact needs one replay case")
    case, = cases
    keys(case, ("name", "program", "timeline", "checks"))
    program = load_program(case["program"], types={"arrow64"})
    payload = json.dumps(dict(case=dict(case, program=program), atol=atol), allow_nan=False)

    with TemporaryDirectory(prefix="volumes-fly-") as directory:
        runner = Path(directory) / "full.mjs"
        runner.write_text(full_runner_source(part), encoding="utf-8")
        try:
            result = subprocess.run(
                ["node", str(HERE / "verify_fly.mjs"), str(runner)],
                input=payload, encoding="utf-8", capture_output=True, check=False,
            )
        except FileNotFoundError as exc:
            raise ValueError("Fly verification requires Node.js on PATH") from exc
    require(result.returncode == 0, result.stderr.strip() or f"Node exited with {result.returncode}")
    return result.stdout.strip()
