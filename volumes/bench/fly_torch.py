"""Time a homogeneous batch of one-tick field boards against a fly_replay capture."""

import argparse
import json
import math
import time
from pathlib import Path

import torch


import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from torch_board import BatchedBoard


def run(board, cases, device):
    p = board["program"]
    def pack(key, names):
        return torch.tensor([[[row[key][k] for k in names] for row in trace] for trace in cases],
                            dtype=torch.float64)

    inputs = pack("inputs", p["inputs"])
    outputs = pack("outputs", p["outputs"])
    ticks = inputs.shape[1]
    for batch in (1, 8, 64, 256):
        model = BatchedBoard(board, batch, device)
        ids = torch.arange(batch)
        # All backends see the same two traces, staggered across creatures for timing.
        streams = inputs[(ids % 2)[None, :], (torch.arange(240)[:, None] + ids) % ticks]
        error = 0.0
        for case in range(len(cases)):
            model.reset()
            for tick in range(ticks):
                observed = model.step(inputs[case, tick].expand(batch, -1, -1))
                expected = outputs[case, tick].expand_as(observed)
                torch.testing.assert_close(observed, expected, rtol=1e-10, atol=1e-10)
                error = max(error, (observed - expected).abs().max().item())
        model.reset()
        times = []
        for tick, drives in enumerate(streams):
            start = time.perf_counter()
            model.step(drives)
            elapsed = time.perf_counter() - start
            if tick >= 40:
                times.append(elapsed)
        print(json.dumps(dict(device=device, batch=batch, max_error=error,
                              p99_ms=1000 * sorted(times)[math.ceil(.99 * len(times)) - 1],
                              creature_ticks_s=batch * len(times) / sum(times))), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("board", type=Path)
    parser.add_argument("replay", type=Path)
    args = parser.parse_args()
    board, cases = [json.loads(path.read_text()) for path in (args.board, args.replay)]
    torch.set_num_threads(1)
    with torch.inference_mode():
        for device in ["cpu"] + (["cuda"] if torch.cuda.is_available() else []):
            run(board, cases, device)

