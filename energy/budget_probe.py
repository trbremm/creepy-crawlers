"""Replay a held sum on three shelf volumes with continuous drive and a rest interval."""
import argparse
import json
from pathlib import Path
import sys

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "library"))
import density
import lib


@torch.no_grad()
def trial(seed):
    strip = density.DenseStrip([None, lib.load(f"sum_avg_s{seed}"), None], 1, True, np.random.default_rng(42))
    fields = torch.tensor([[[0.4, 0.0], [0.2, 0.0]]])
    records = {}
    for mode in ("ordinary", "plentiful", "continuous", "rested"):
        h = strip.zeros(1)
        reserve = h.new_full((1,), 2)
        records[mode] = trace = []
        for tick in range(1, 251):
            if mode == "ordinary":
                h, out = strip.step(h, fields)
            else:
                h, out, reserve = strip.step_budgeted(
                    h, fields, reserve, capacity=2, recharge=2 if mode == "plentiful" else 0.02,
                    awake=mode != "rested" or not 101 <= tick <= 200)
                assert 0 <= reserve.item() <= 2
            trace.append(dict(x=out[0, 1, 0].item(), reserve=None if mode == "ordinary" else reserve.item()))
    assert [r["x"] for r in records["ordinary"]] == [r["x"] for r in records["plentiful"]]
    h, _ = strip.step(strip.zeros(1), fields)
    mixed, _, charge = strip.step_budgeted(h.repeat(2, 1), fields.repeat(2, 1, 1),
                                          h.new_tensor([0., 2.]), capacity=2, recharge=0)
    expected, _ = strip.step(h.repeat(2, 1), fields.repeat(2, 1, 1))
    assert torch.equal(mixed[1], expected[1]) and charge[0] == 0
    assert torch.equal(mixed[0, strip.isf], expected[0, strip.isf])
    assert torch.equal(mixed[0, ~strip.isf], (1-density.PT.ALPHA)*h[0, ~strip.isf])
    return records


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    path = parser.parse_args().output
    results = {seed: trial(seed) for seed in (1, 2, 3)}
    with path.open("x", encoding="utf-8") as file:
        json.dump(results, file, allow_nan=False)
    for seed, modes in results.items():
        print(seed, {m: round(np.mean([x["x"] for x in rows[205:210]]), 4) for m, rows in modes.items()},
              "rested reserve at wake", round(modes["rested"][199]["reserve"], 4))
