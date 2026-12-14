"""Screen zeta-derived hold-arm locations with frozen ribbon checkpoints.

Requires mpmath in addition to the ribbon's NumPy and PyTorch dependencies.
Run python ribbon/zeta_layout.py docs/volume/results/zeta_layout_20261211.json
"""

import argparse
import json
import math
import os
from pathlib import Path

import mpmath
import numpy as np
import torch

# These are the settings of the frozen checkpoints.
os.environ.update(D="4", AXIS="1", T="16", OPEN="0", SEAMS="none")
import loopmem as memory


ROOT = Path(__file__).resolve().parent
ARM_SLICES = 8
PATTERNS = 24
WAITS = (20, 320)


def arc(first_zero):
    start = float(mpmath.zetazero(first_zero).imag)
    stop = float(mpmath.zetazero(first_zero + 1).imag)
    trace = np.array([complex(mpmath.zeta(complex(0.5, t)))
                      for t in np.linspace(start, stop, 513)])
    trace[[0, -1]] = 0
    distance = np.r_[0, np.cumsum(np.abs(np.diff(trace)))]
    count = 8 * max(1, round(distance[-1] / 3))
    steps = np.linspace(0, distance[-1], count, endpoint=False)
    points = np.interp(steps, distance, trace.real) + 1j * np.interp(steps, distance, trace.imag)
    return points / (distance[-1] / count), float(distance[-1]), [start, stop]


def layouts(points, rng):
    """Rank close approaches by separation and difference in strand direction."""
    count = len(points)
    tangent = np.roll(points, -1) - np.roll(points, 1)
    tangent /= np.abs(tangent)
    difference = points[None, :] - points[:, None]
    distance = np.abs(difference)
    alignment = np.abs((tangent[:, None].conj() * tangent[None, :]).real)
    spacing = np.arange(count)[None, :] - np.arange(count)[:, None]
    eligible = (spacing >= 3) & (spacing <= count - 3)
    rank = np.where(eligible, np.exp(-0.5 * (distance / 1.6) ** 2) * (1 - alignment), -1)
    anchors = np.array(np.unravel_index(rank.argmax(), rank.shape))
    normals = 1j * tangent
    toward_other = (normals[anchors].conj() * (points[anchors[::-1]] - points[anchors])).real
    sides = np.where(toward_other > 0, -1, 1)

    for offset in [0, *rng.choice(np.arange(1, count), size=6, replace=False)]:
        indices = (anchors + offset) % count
        outward = normals[indices] * sides
        sockets = points[indices] + 0.85 * outward
        separation = points[None, :] - sockets[:, None]
        radius = np.abs(separation)
        radial = np.maximum(0, 1 - (radius / 2.25) ** 2) ** 2
        cosine = (separation * (-outward[:, None]).conj()).real / np.maximum(radius, 1e-9)
        directional = radial * (cosine >= math.cos(math.radians(25)))
        ideal = np.eye(count)[indices]
        kernels = np.stack([ideal, radial / radial.sum(1, keepdims=True),
                            directional / directional.sum(1, keepdims=True)])
        yield dict(offset=int(offset), anchors=indices.tolist(), sockets=xy(sockets),
                   weights=kernels.tolist())


def xy(points):
    return np.stack((points.real, points.imag), axis=1).tolist()


class FrozenVolume:
    def __init__(self, mode, seed, length, opened=False):
        memory.T, memory.OPEN = length, opened
        suffix = "_open" if opened else ""
        path = ROOT / "runs" / f"loopmem_{mode}_none_s{seed}{suffix}.pt"
        self.net = memory.make_net(seed)
        self.net.load_state_dict(torch.load(path, weights_only=True)["state"])
        i, j, bands, axis, self.count, self.coordinate = memory.bands(self.net, {})
        self.length = length
        self.bias = self.net.bias.repeat(length, 1)
        self.recall = self.bias + self.net.grec.repeat(length, 1)
        self.gain = self.net.gin.repeat(length, 1, 1)
        self.readout = self.net.ro.repeat(length, 1)
        basis = torch.zeros(self.count, self.count, 8)
        basis[i, j] = torch.cat((bands, bands * axis[:, None]), dim=1)
        matrices = torch.cat((self.net.B, self.net.G))
        dimension = self.count * memory.D
        self.coupling = torch.einsum("ijk,kde->idje", basis, matrices).reshape(dimension, dimension).T.contiguous()

    def update(self, state, drive, noise):
        heard = (state.flatten(1) @ self.coupling).reshape_as(state)
        response = torch.tanh(state @ self.net.A.T + heard + drive)
        scale = memory.W2.ALPHA
        return (1 - scale) * state + scale * response + noise

    def read_at(self, field, waits, noise_seed):
        """Return the two recall frames from a copy of the state at each wait."""
        batch, distinct, points = field.shape
        store = (self.gain[:, :, 0] * field.flatten(0, 1)[..., None]
                 + self.gain[:, :, 1] + self.bias)
        generator = torch.Generator().manual_seed(noise_seed)

        def noise(source):
            # Match perturbations across placements, ports and ideal reads.
            draw = torch.randn(batch, 1, points, memory.D, generator=source)
            return (memory.W2.NOISE * draw.expand(-1, distinct, -1, -1)).flatten(0, 1)

        state = torch.zeros(batch * distinct, points, memory.D)
        for _ in range(3):
            state = self.update(state, store, noise(generator))
        results = {}
        for wait in range(max(waits) + 1):
            if wait in waits:
                recall = state
                recall_noise = torch.Generator()
                recall_noise.set_state(generator.get_state())
                frames = []
                for step in range(4):
                    recall = self.update(recall, self.recall, noise(recall_noise))
                    if step >= 2:
                        frames.append((recall * self.readout).sum(-1).reshape(batch, distinct, points)
                                      + self.net.c)
                results[wait] = torch.stack(frames)
            if wait < max(waits):
                state = self.update(state, self.bias, noise(generator))
        return results


def kept(prediction, target, dims):
    return 1 - (prediction - target).square().mean(dims) / target.square().mean(dims)


@torch.no_grad()
def trial(seed, points, placements, scene_seed):
    length = len(points)
    travel = FrozenVolume("travel", seed, length)
    hold = FrozenVolume("hold", seed, ARM_SLICES, opened=True)
    generator = torch.Generator().manual_seed(scene_seed)
    size, phase = memory.patterns(generator, PATTERNS)
    lap = 2 * length
    # Recalls score at 3 and 4 ticks beyond the idle wait. Start three
    # ticks early so that the first read is exactly one lap after storing.
    field = memory.comps(travel.coordinate, size, phase, torch.zeros(PATTERNS)).sum(-1)
    reads = travel.read_at(field[:, None], (lap - 3,), scene_seed + 1)[lap - 3][:, :, 0]
    target = torch.stack((field, memory.comps(travel.coordinate, size, phase,
                                            torch.full((PATTERNS,), 0.5)).sum(-1)))
    lap_kept = float(kept(reads, target, (0, 1, 2)))
    read = reads[0].reshape(PATTERNS, length, memory.K).mean(-1)
    kernels = torch.tensor([item["weights"] for item in placements], dtype=read.dtype)
    samples = torch.einsum("bt,gmrt->bgmr", read, kernels)
    ideal = samples[:, :, :1]
    wrong_source = (samples - ideal).square().mean(0).sqrt()
    other_anchor = kernels[:, 0].flip(1)
    other_port = (kernels * other_anchor[:, None]).sum(-1)

    hold_size, hold_phase = memory.patterns(generator, PATTERNS)
    fields = memory.comps(
        hold.coordinate,
        hold_size.repeat_interleave(samples[0].numel(), 0),
        (hold_phase[:, None, :] + samples.flatten(1)[..., None]).flatten(0, 1),
        torch.zeros(samples.numel()),
    ).sum(-1).reshape(*samples.shape, hold.count)
    intended = fields[None, :, :, :1, :, -2 * memory.K:]
    decoded = hold.read_at(fields.flatten(1, 3), WAITS, scene_seed + 2)
    tips = {wait: kept(frames.reshape(2, *fields.shape)[..., -2 * memory.K:],
                       intended, (0, 1, 5)).tolist() for wait, frames in decoded.items()}
    return dict(seed=seed, lap_kept=lap_kept, wrong_source_rms=wrong_source.tolist(),
                other_anchor_weight=other_port.tolist(), tip_kept=tips,
                example_ring=read[0].tolist(), example_capture=samples[0].tolist(),
                example_tip={wait: frames[-1, 0].reshape(*fields.shape[1:])[..., -2 * memory.K:]
                             .reshape(*samples.shape[1:], 2, memory.K).mean(-1).tolist()
                             for wait, frames in decoded.items()})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--first-zero", type=int, default=1)
    parser.add_argument("--arcs", type=int, default=3)
    args = parser.parse_args()
    torch.set_num_threads(2)
    output = dict(modes=["ideal", "radial", "directional"], patterns=PATTERNS, arcs=[])
    for zero in range(args.first_zero, args.first_zero + args.arcs):
        points, length, interval = arc(zero)
        placements = list(layouts(points, np.random.default_rng(5500 + zero)))
        trials = []
        for seed in (1, 2, 3):
            result = trial(seed, points, placements, 7200 + zero)
            trials.append(result)
            print(f"Arc {zero}, {len(points)} slices, seed {seed}: lap {result['lap_kept']:.3f}",
                  flush=True)
        output["arcs"].append(dict(zero=zero, interval=interval, arc_length=length,
                                   points=xy(points), placements=placements, trials=trials))
    with args.output.open("x", encoding="utf-8") as file:
        json.dump(output, file, allow_nan=False, separators=(",", ":"))
        file.write("\n")


if __name__ == "__main__":
    main()
