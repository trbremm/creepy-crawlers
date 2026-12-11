"""Calibrate host-visible p99 tick latency, or validate an existing profile."""

import argparse
import json
import math
import random
from pathlib import Path
import statistics
import sys
import time

import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from torch_board import BatchedBoard, fingerprint, select_backend
from native_board import NativeBoard, digest


def check_native_replay(board, cases):
    p = board["program"]
    model = NativeBoard(board, len(cases))
    worst = 0.
    for _ in range(2):
        model.reset()
        for rows in zip(*cases, strict=True):
            drives = torch.tensor([[row["inputs"][k] for k in p["inputs"]] for row in rows], dtype=torch.float64)
            expected = torch.tensor([[row["outputs"][k] for k in p["outputs"]] for row in rows], dtype=torch.float64)
            observed = model.step(drives)
            torch.testing.assert_close(observed, expected, rtol=1e-10, atol=1e-10)
            worst = max(worst, (observed - expected).abs().max().item())
    return worst


def measure(board, inputs, batch, round_id, native, rotation):
    models = {d: BatchedBoard(board, batch, d) for d in ("cpu", "cuda")}
    if native:
        models["native"] = NativeBoard(board, batch)
    ids = torch.arange(batch)
    devices = list(models)
    start_index = rotation % len(devices)
    order = devices[start_index:] + devices[:start_index]
    ticks = torch.arange(250)[:, None] + round_id * 37 + ids
    streams = inputs[ids % len(inputs), ticks % inputs.shape[1]]
    samples = {}
    for device in order:
        times = []
        for i, drives in enumerate(streams):
            start = time.perf_counter_ns()
            result = models[device].step(drives)
            elapsed = time.perf_counter_ns() - start
            if i >= 50:
                times.append(elapsed)
        samples[device] = sorted(times)[math.ceil(.99 * len(times)) - 1] / 1e6
        if device == order[0]:
            expected = result
        else:
            torch.testing.assert_close(result, expected, rtol=1e-10, atol=1e-10)
    return samples


def fit(rows):
    cutoff = None
    for size in sorted(rows, reverse=True):
        ratios = [r["cuda"] / r["cpu"] for r in rows[size]]
        if statistics.median(ratios) > .9 or sum(r < 1 for r in ratios) <= len(ratios) // 2:
            break
        cutoff = size
    return cutoff


def native_choices(rows, cutoff):
    wins, cpu_wins = {}, {}
    previous = False
    for batch, samples in sorted(rows.items()):
        ratios = {d: statistics.median(r["native"] / r[d] for r in samples) for d in ("cpu", "cuda")}
        clear_win = max(ratios.values()) <= .9
        # Keep a proven native CPU path through near ties with PyTorch CPU.
        # The cutoff anchor can bound the open interval just below CUDA.
        retained = previous and (cutoff is None or batch <= cutoff) and ratios["cpu"] <= 1.05
        wins[batch] = clear_win
        cpu_wins[batch] = previous = clear_win or retained
    return dict(native_wins=wins, native_cpu_wins=cpu_wins)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("board", "replay", "output"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--validate", type=Path)
    parser.add_argument("--sizes", nargs="+", type=int, default=list(range(64, 257, 16)))
    parser.add_argument("--rounds", type=int, default=3)
    parser.add_argument("--native", action="store_true", help="Include the compiled C++ backend")
    args = parser.parse_args()
    if args.rounds < 3 or min(args.sizes) < 1 or args.output.exists():
        parser.error("Use at least three rounds, positive sizes and a fresh output path")
    if not torch.cuda.is_available():
        parser.error("Calibration requires an available CUDA device")
    torch.set_num_threads(1)
    board = json.loads(args.board.read_text())
    cases = json.loads(args.replay.read_text())
    inputs = torch.tensor([[[r["inputs"][k] for k in board["program"]["inputs"]] for r in trace]
                           for trace in cases], dtype=torch.float64)
    target = fingerprint(board)
    profile = json.loads(args.validate.read_text()) if args.validate else None
    if profile and profile["target"] != target:
        parser.error("Validation target differs from calibration")
    if args.native and not digest(board):
        parser.error("Build this board with volumes/native_board.py first")
    if profile and args.native and profile.get("native_digest") != digest(board):
        parser.error("Native binary differs from calibration")
    replay_error = check_native_replay(board, cases) if args.native else None
    rows = {b: [] for b in sorted(set(args.sizes))}
    for i in range(args.rounds):
        sizes = list(rows)
        random.Random((991 if profile else 167) + i).shuffle(sizes)
        for j, b in enumerate(sizes):
            samples = measure(board, inputs, b, i + (4 if profile else 0) + 2 * j,
                              args.native, i + (1 if profile else 0))
            rows[b].append(samples)
    report = dict(target=target, min_batch=min(rows), max_batch=max(rows), samples_ms=rows)
    if args.native:
        report.update(native_digest=digest(board), native_max_replay_error=replay_error)
    if profile:
        report["choices"] = {b: select_backend(board, b, profile) for b in rows}
    else:
        report["cuda_from"] = fit(rows)
        if args.native:
            # Interpolate only between adjacent sizes where native won at both ends.
            report.update(native_choices(rows, report["cuda_from"]))
    with args.output.open("x") as f:
        json.dump(report, f, indent=2)
    for b, samples in rows.items():
        print(b, {d: round(statistics.median(r[d] for r in samples), 3) for d in samples[0]})
    if profile:
        print("Selected backends:", report["choices"])
    else:
        print("PyTorch CUDA cutoff:", report["cuda_from"])
        if args.native:
            print("Native winning sizes:", [b for b, won in report["native_wins"].items() if won])


if __name__ == "__main__":
    with torch.inference_mode():
        main()
