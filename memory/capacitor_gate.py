"""Test a leaky write gate on the frozen shelf bit used for slow memory."""

import argparse
import json
from pathlib import Path

import numpy as np
import torch

import bitschool
from latch import lib


COUNT = 32
PART = "bit_ring_b4_s2"
START, CHANGE = 16, 74
WRITE_TICKS, WRITE_LEVEL = 6, 0.8
THRESHOLD, RETENTION = 0.45, 0.75
MODES = ("native", "raw_gate", "capacitor", "capacitor_reset")
SCENES = {
    "one_tick": [1],
    "two_ticks": [1, 1],
    "spaced_pairs": [1, 1] + [0] * 10 + [1, 1],
    "alternating": [1, -1] * 4,
    "four_ticks": [1] * 4,
    "six_ticks": [1] * 6,
    "ten_ticks": [1] * 10,
    "dropout": [1, 1, 1, 0, 1, 1],
    "rapid_pairs": [1, 1, 0, 0] * 4,
}


def cue_pair():
    rng = torch.Generator().manual_seed(93801)
    sign = torch.cat((torch.ones(COUNT // 2), -torch.ones(COUNT // 2)))
    amplitude = 0.65 + 0.3 * torch.rand(COUNT, 2, generator=rng)
    return sign * amplitude[:, 0], -sign * amplitude[:, 1]


def gate(signals, retention, reset_after_gap=False):
    """Convert threshold crossings to shelf-compatible write pulses."""
    state = torch.zeros_like(signals[..., 0])
    previous = torch.zeros_like(state)
    output = torch.zeros_like(signals)
    accumulated = torch.zeros_like(signals)
    triggers = torch.zeros_like(signals)
    remaining = torch.zeros_like(state, dtype=torch.int64)
    silence = torch.zeros_like(remaining)
    polarity = torch.zeros_like(state)
    for tick in range(signals.shape[-1]):
        sample = signals[..., tick]
        state = retention * state + (1 - retention) * sample
        if reset_after_gap:
            silence = torch.where(sample == 0, silence + 1, 0)
            state = torch.where(silence >= 2, 0, state)
        level = torch.where(state.abs() >= THRESHOLD, state.sign(), 0)
        accept = (level != 0) & (level != previous) & (remaining == 0)
        polarity = torch.where(accept, level, polarity)
        remaining = torch.where(accept, WRITE_TICKS, remaining)
        output[..., tick] = torch.where(remaining > 0, WRITE_LEVEL * polarity, 0)
        accumulated[..., tick] = state
        triggers[..., tick] = torch.where(accept, level, 0)
        remaining = (remaining - 1).clamp_min(0)
        previous = level
    return output, accumulated, triggers


def batch(first, second):
    ticks = CHANGE + max(map(len, SCENES.values())) + WRITE_TICKS + 320
    signals = torch.zeros(len(SCENES), COUNT, ticks)
    for row, pattern in enumerate(SCENES.values()):
        signals[row, :, CHANGE:CHANGE + len(pattern)] = second[:, None] * torch.tensor(pattern)
    raw, _, raw_triggers = gate(signals, 0)
    buffered, charge, triggers = gate(signals, RETENTION)
    reset, reset_charge, reset_triggers = gate(signals, RETENTION, reset_after_gap=True)
    writes = torch.stack((signals, raw, buffered, reset))
    writes[..., START:START + WRITE_TICKS] = first[:, None]
    return signals, writes, (charge, reset_charge), (None, raw_triggers, triggers, reset_triggers)


def score(traces, triggers, first, second):
    rows = []
    for scene, (name, pattern) in enumerate(SCENES.items()):
        end = CHANGE + len(pattern) - 1
        # Leave time for a pulse opened on the last cue tick to finish.
        early, late = end + WRITE_TICKS + 20, end + WRITE_TICKS + 320
        for mode, tag in enumerate(MODES):
            output = traces[mode, scene]
            events = triggers[mode]
            b_start = None if events is None else (events[scene] * second.sign()[:, None]) > 0
            latency = None
            if b_start is not None and b_start.any():
                delay = b_start.int().argmax(-1)[b_start.any(-1)] - CHANGE
                latency = [int(delay.min()), int(delay.max())]
            counts = {}
            for label, tick in (("after_20", early), ("after_320", late)):
                a = int((output[:, tick] * first.sign() > 0.30).sum())
                b = int((output[:, tick] * second.sign() > 0.30).sum())
                counts[label] = dict(a=a, b=b, undecided=COUNT - a - b)
            rows.append(dict(scene=name, mode=tag,
                             initial_a=int((output[:, CHANGE - 1] * first.sign() > 0.30).sum()),
                             ever_b=int(((output[:, CHANGE:] * second.sign()[:, None]) > 0.30).any(-1).sum()),
                             triggered_b=None if b_start is None else int(b_start.any(-1).sum()),
                             latency=latency, **counts))
    return rows


@torch.no_grad()
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    first, second = cue_pair()
    signals, writes, charge, triggers = batch(first, second)
    part = lib.load(PART)
    result = dict(part=PART, trials=COUNT, retention=RETENTION, threshold=THRESHOLD,
                  write_ticks=WRITE_TICKS, change=CHANGE, scenes=SCENES, runs=[])
    for density in (1, 2):
        for placement in (536, 537, 538):
            strip = bitschool.DN.DenseStrip(bitschool.slots_for(part, 4), density, True,
                                           np.random.default_rng(placement), loop=True)
            traces = bitschool.run(strip, writes.flatten(0, 2), 4).mean(-1).reshape_as(writes)
            row = dict(density=density, placement=placement,
                       scores=score(traces, triggers, first, second))
            example = 0
            clip = slice(0, CHANGE + 43)
            row["example"] = dict(
                cues=signals[:, example, clip].tolist(),
                charge=[item[:, example, clip].tolist() for item in charge],
                writes=writes[:, :, example, clip].tolist(),
                outputs=traces[:, :, example, clip].tolist())
            result["runs"].append(row)
            print(f"{density}x, placement {placement}: {len(SCENES)} scenarios", flush=True)
    with args.output.open("x", encoding="utf-8") as file:
        json.dump(result, file, allow_nan=False, separators=(",", ":"))
        file.write("\n")


if __name__ == "__main__":
    main()
