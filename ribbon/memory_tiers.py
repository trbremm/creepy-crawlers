"""Replay a cue change on frozen fast, delay and open hold volumes."""

import argparse
import json
from pathlib import Path
import sys

import numpy as np
import torch

from zeta_layout import FrozenVolume, kept, memory

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "memory"))
import bitschool
from latch import Ring, lib


COUNT = 32
START = 16
PULSE = 6
CHANGE = START + 12
FIRST_END = START + PULSE - 1
REWRITE = FIRST_END + 321
LAST_END = REWRITE + PULSE - 1
SAMPLES = (FIRST_END + 320, LAST_END + 20, LAST_END + 320)
HORIZONS = (8, 16, 24, 32)
RELAY_NAMES = ("relay_avg_s2", "relay_avg_s3", "relay_dens_norm_s2")
FAST_NAME = "bit_ring_b4_s2"
LAYOUTS = {"zeta": (8, 24, 24), "doubling": (8, 16, 32)}


def cue_pair():
    rng = torch.Generator().manual_seed(93801)
    sign = torch.cat((torch.ones(COUNT // 2), -torch.ones(COUNT // 2)))
    amplitude = 0.65 + 0.3 * torch.rand(COUNT, 2, generator=rng)
    return sign * amplitude[:, 0], -sign * amplitude[:, 1]


def cues(first, second, ticks):
    line = torch.zeros(COUNT, ticks)
    line[:, START:START + PULSE] = first[:, None]
    line[:, CHANGE:CHANGE + PULSE] = second[:, None]
    return line


def right(value, expected):
    return int(((value * expected.sign()) > 0.30).sum())


def fast_read(part, first, second, density):
    strip = bitschool.DN.DenseStrip(bitschool.slots_for(part, 4), density, True,
                                   np.random.default_rng(535), loop=True)
    return bitschool.run(strip, cues(first, second, SAMPLES[-1] + 1), 4).mean(-1)


def gated_bit(part, first, second, fast, density):
    line = torch.zeros(COUNT, SAMPLES[-1] + 1)
    line[:, START:START + PULSE] = first[:, None]
    locked = line.clone()
    line[:, REWRITE:LAST_END + 1] = fast[:, REWRITE - 1, None]
    strip = bitschool.DN.DenseStrip(bitschool.slots_for(part, 4), density, True,
                                   np.random.default_rng(536), loop=True)
    traces = bitschool.run(strip, torch.cat((line, locked)), 4).mean(-1)
    expected = (first, second, second)
    return dict(correct={tick: dict(gated=right(traces[:COUNT, tick], cue),
                                    locked=right(traces[COUNT:, tick], first))
                         for tick, cue in zip(SAMPLES, expected)},
                example=traces[0].tolist(), locked_example=traces[COUNT].tolist())


def delays(relay, first, second, density):
    line = cues(first, second, START + max(HORIZONS) * 2 + PULSE)
    active = torch.zeros(line.shape[1], dtype=torch.bool)
    active[START:START + PULSE] = True
    active[CHANGE:CHANGE + PULSE] = True
    traces = {}
    for length, copy in [(length, 0) for length in HORIZONS] + [(24, 1)]:
        ring = Ring(relay, length, density, 810 + length + 300 * copy, COUNT)
        reads = []
        for tick, cue in enumerate(line.T):
            drive = cue if active[tick] else ring.last()
            reads.append(ring.step(drive)[:, -1])
        traces[length, copy] = torch.stack(reads, dim=1)
    return traces


def delay_scores(traces, first):
    # Query age is measured from the middle of the first write.
    center = START + PULSE // 2
    by_length = {length: right(traces[length, 0][:, center + length], first)
                 for length in HORIZONS}
    queries = {}
    for name, lengths in LAYOUTS.items():
        queries[name] = {}
        for age in HORIZONS:
            length = min(lengths, key=lambda value: (abs(value - age), value))
            trace = traces[length, 0]
            if lengths.count(length) == 2:
                trace = (trace + traces[length, 1]) / 2
            samples = trace[:, center + age]
            queries[name][age] = dict(length=length, correct=right(samples, first),
                                       mean_signed=float((samples * first.sign()).mean()))
    return dict(first_return=by_length, queries=queries,
                extra_24_correct=right(traces[24, 1][:, center + 24], first),
                example={length: traces[length, 0][0].tolist() for length in HORIZONS},
                extra_24_example=traces[24, 1][0].tolist())


def hold_scores(seed, first, second, fast, write_ticks):
    volume = FrozenVolume("hold", seed, 8, opened=True)
    generator = torch.Generator().manual_seed(94112)
    amplitude, phase = memory.patterns(generator, COUNT)
    wave = memory.comps(volume.coordinate, amplitude, phase, torch.zeros(COUNT)).sum(-1)
    field_a, field_b = first.sign()[:, None] * wave, second.sign()[:, None] * wave
    roots = torch.arange(volume.count) < memory.K
    modes = ("whole", "root", "locked", "cold")
    all_points = torch.ones_like(roots)
    gates = torch.stack((all_points, roots, all_points, all_points))[None, :, :, None]
    forwarded = fast[:, REWRITE - 1]
    valid = forwarded.abs() > 0.30
    actual_b = forwarded.sign()[:, None] * wave
    network_state = torch.zeros(COUNT * len(modes), volume.count, memory.D)
    noise = torch.randn(SAMPLES[-1] + 5, COUNT, volume.count, memory.D, generator=generator)

    def perturb(tick):
        return (memory.W2.NOISE * noise[tick, :, None].expand(-1, len(modes), -1, -1)).flatten(0, 1)

    def write(field, mask):
        encoded = volume.gain[:, :, 0] * field[:, :, None] + volume.gain[:, :, 1]
        return volume.bias + (encoded[:, None] * mask).flatten(0, 1)

    first_drive = write(field_a, gates.expand(COUNT, -1, -1, -1))
    rewrite_gate = gates.expand(COUNT, -1, -1, -1).clone()
    rewrite_gate[:, modes.index("locked")] = False
    rewrite_gate &= valid[:, None, None, None]
    second_drive = write(actual_b, rewrite_gate)
    checkpoints = {}
    for tick in range(SAMPLES[-1] + 1):
        if tick == FIRST_END - write_ticks + 1:
            network_state.reshape(COUNT, len(modes), volume.count, memory.D)[:, modes.index("cold")] = 0
        if FIRST_END - write_ticks < tick <= FIRST_END:
            drive = first_drive
        elif LAST_END - write_ticks < tick <= LAST_END:
            drive = second_drive
        else:
            drive = volume.bias
        network_state = volume.update(network_state, drive, perturb(tick))
        if tick not in SAMPLES:
            continue
        read_state = network_state
        frames = []
        for step in range(1, 5):
            read_state = volume.update(read_state, volume.recall, perturb(tick + step))
            if step >= 3:
                frames.append(((read_state * volume.readout).sum(-1) + volume.net.c)
                              .reshape(COUNT, len(modes), volume.count))
        result = torch.stack(frames)
        checkpoints[tick] = {}
        for index, name in enumerate(modes):
            prediction = result[:, :, index, -2 * memory.K:]
            tap_a, tap_b = field_a[:, -2 * memory.K:], field_b[:, -2 * memory.K:]
            toward_a = (prediction.mean(0) * tap_a).sum(-1)
            checkpoints[tick][name] = dict(
                kept_a=float(kept(prediction, tap_a[None], (0, 1, 2))),
                kept_b=float(kept(prediction, tap_b[None], (0, 1, 2))),
                picks_a=int((toward_a > 0).sum()), picks_b=int((toward_a < 0).sum()),
                example=prediction[:, 0].mean(0).reshape(2, memory.K).mean(-1).tolist(),
            )
    return dict(seed=seed, fast_write_correct=right(forwarded, second), checkpoints=checkpoints)


@torch.no_grad()
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    first, second = cue_pair()
    fast_part = lib.load(FAST_NAME)
    data = dict(trials=COUNT, layouts=LAYOUTS, query_ages=HORIZONS, fast_part=FAST_NAME,
                hold_write_ticks=(3, 6),
                ticks=dict(start=START, change=CHANGE, rewrite=REWRITE, samples=SAMPLES),
                cue_example=[float(first[0]), float(second[0])], densities=[])
    for density in (1, 2):
        fast = fast_read(fast_part, first, second, density)
        fast_times = (START + 10, CHANGE + 10, REWRITE - 1)
        row = dict(density=density, fast=dict(
            correct={tick: right(fast[:, tick], first if tick < CHANGE else second)
                     for tick in fast_times}, example=fast[0].tolist()), delays=[], holds=[],
                   gated_bit=gated_bit(fast_part, first, second, fast, density))
        for name in RELAY_NAMES:
            row["delays"].append(dict(part=name,
                                       **delay_scores(delays(lib.load(name), first, second, density), first)))
        # The frozen analog arm retains its training density. The upstream
        # fast volume varies in density in both runs.
        for write_ticks in data["hold_write_ticks"]:
            for seed in (1, 2, 3):
                row["holds"].append(dict(write_ticks=write_ticks,
                                         **hold_scores(seed, first, second, fast, write_ticks)))
        print(f"Finished {density}x fast and delay boards", flush=True)
        data["densities"].append(row)
    with args.output.open("x", encoding="utf-8") as file:
        json.dump(data, file, allow_nan=False, separators=(",", ":"))
        file.write("\n")


if __name__ == "__main__":
    main()
