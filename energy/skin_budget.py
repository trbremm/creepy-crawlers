"""Replay matched taps through a frozen drum skin with alternative resource-sharing rules."""
import argparse
import json
import math
from pathlib import Path
import sys

import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "walk"))
import tentskin_drum as drum

SPACING = 0.025
CENTER, REFERENCE = 24, 48
CAPACITY, SUPPLY = 2., .05
WAITS = (0, 4, 16, 48)
OFFSETS = (0, -1, 1, -2, 2, -4, 4, -8, 8)


def step(reserve, demand, mode):
    """Reserve and demand are per patch, in units of one reference tap."""
    available = (reserve + SUPPLY).clamp(max=CAPACITY)
    if mode == "exchange":
        flow = 0.2 * (available[..., 1:] - available[..., :-1])
        available[..., :-1] += flow
        available[..., 1:] -= flow
    elif mode == "shared":
        grant = torch.minimum(torch.ones_like(demand[..., :1]),
                              available.sum(-1, keepdim=True) / demand.sum(-1, keepdim=True).clamp_min(1e-12))
        paid = demand * grant
        return (available-paid).mean(-1, keepdim=True).expand_as(demand), paid
    elif mode == "unlimited":
        return reserve, demand
    elif mode != "local":
        raise ValueError(mode)
    paid = torch.minimum(available, demand)
    return available-paid, paid


@torch.no_grad()
def trial(seed):
    model = drum.load(seed)
    n = len(drum.K.cells(SPACING)[0])
    scenes = [(offset, paired) for offset in OFFSETS for paired in (False, True)]
    inputs = torch.zeros(len(scenes), n, 2*drum.K.KT)
    for row, (offset, paired) in enumerate(scenes):
        inputs[row, CENTER+offset, :drum.K.KT] = math.log1p(5)
        if paired:
            inputs[row, REFERENCE, :drum.K.KT] = math.log1p(5)
    q, side = model.qs(inputs)
    unit = q[0, CENTER].item()
    assert unit > 0
    field = model(inputs[:, None], SPACING)
    assert torch.equal(field, model.field(q, side, SPACING))
    demand = q / unit
    pulse = torch.zeros(1, n)
    pulse[0, CENTER] = 1
    quiet = torch.zeros_like(pulse)
    rows = []
    for mode in ("local", "exchange", "shared", "unlimited"):
        full = torch.full_like(pulse, CAPACITY)
        state = full
        for tick in range(80):
            state, _ = step(state, pulse if tick % 2 else quiet, mode)
        for wait in range(max(WAITS)+1):
            if wait in WAITS:
                # The sham stays fully supplied throughout its identical silent history.
                _, paid = step(state.expand_as(q), demand, mode)
                _, sham = step(full.expand_as(q), demand, mode)
                assert torch.allclose(sham, demand) and torch.all(paid <= demand + 1e-6)
                observed = model.field(paid*unit, side, SPACING)
                for i, (offset, paired) in enumerate(scenes):
                    loc = CENTER+offset
                    rows.append(dict(seed=seed, mode=mode, wait=wait, offset=offset, paired=paired,
                                     source_ratio=float(paid[i,loc]/sham[i,loc]),
                                     field_ratio=float(observed[i,loc,0]/field[i,loc,0]),
                                     reserve=float(state[0,loc]), sham_port=float(field[i,loc,0]),
                                     port=float(observed[i,loc,0])))
            state, _ = step(state, quiet, mode)
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    torch.set_num_threads(1)
    rows = [r for seed in (1,2,3) for r in trial(seed)]
    with args.output.open("x", encoding="utf-8") as file:
        json.dump(rows, file, allow_nan=False, separators=(",", ":"))
