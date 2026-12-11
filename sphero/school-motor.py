"""Fit two-ring motor volumes to delayed raw BOLT teacher trajectories."""

import argparse
import json
import math
from pathlib import Path

import numpy as np
import torch
from torch import nn


ANCHORS = 24
SEEDS = (11, 29, 47)
WINDOW = 30


class MotorVolume(nn.Module):
    def __init__(self, recurrent, use_motor_history):
        super().__init__()
        self.recurrent = recurrent
        self.use_motor_history = use_motor_history
        self.field = nn.Parameter(torch.randn(2, ANCHORS, 8) * 0.6)
        self.raw_links = nn.Parameter(torch.randn(2, ANCHORS, 4) * 0.25)
        self.motor = nn.Parameter(torch.randn(2, ANCHORS, 2) * 0.2)
        self.bias = nn.Parameter(torch.zeros(2))

    def links(self):
        return 0.8 * torch.tanh(self.raw_links)

    def forward(self, sample, density=1, jitter=0):
        count = round(density * ANCHORS)
        sector = torch.arange(count, dtype=sample.dtype)
        angle = sector * (math.tau / count) + jitter * torch.sin(2.31 * (sector + 1))
        position = (angle / math.tau * ANCHORS) % ANCHORS
        a = position.floor().long()
        b = (a + 1) % ANCHORS
        fraction = (position - a)[None, :, None]

        def place(weights):
            return weights[:, a] + fraction * (weights[:, b] - weights[:, a])

        cosine, sine = angle.cos(), angle.sin()
        x, y, distance, vx, vy, spin, left, right, sense_delay, drive_delay = sample.unbind(-1)
        fields = torch.stack(
            [
                x[..., None] * cosine + y[..., None] * sine,
                vx[..., None] * cosine + vy[..., None] * sine,
                distance[..., None].expand(-1, -1, count),
                spin[..., None].expand(-1, -1, count),
                (left[..., None] * cosine + right[..., None] * sine) * self.use_motor_history,
                sense_delay[..., None].expand(-1, -1, count),
                drive_delay[..., None].expand(-1, -1, count),
                torch.ones_like(x[..., None] * cosine),
            ],
            dim=-1,
        )
        drive = torch.einsum("btni,lni->tbln", fields, place(self.field))
        motor = place(self.motor)
        if not self.recurrent:
            return torch.tanh(torch.einsum("tbln,lno->bto", drive.tanh(), motor) / count + self.bias)

        own, before, after, cross = place(self.links()).unbind(-1)
        rates = sample.new_tensor([0.7, 0.18])[None, :, None]
        state = torch.zeros_like(drive[0])
        states = []
        for field in drive.unbind(0):
            messages = (
                before * state.roll(1, -1) + after * state.roll(-1, -1)
                + cross * state.flip((1,))
            ) / 3
            state = (1 - rates) * state + rates * torch.tanh(field + own * state + messages)
            states.append(state)
        return torch.tanh(torch.einsum("tbln,lno->bto", torch.stack(states), motor) / count + self.bias)

    def export(self, seed):
        def flat(values):
            return values.detach().reshape(-1).tolist()

        return dict(seed=seed, anchors=ANCHORS, recurrent=self.recurrent, field=flat(self.field),
                    links=flat(self.links()), motor=flat(self.motor), bias=flat(self.bias),
                    useMotorHistory=self.use_motor_history)


def train(episodes, seed, recurrent, steps, use_motor_history):
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    model = MotorVolume(recurrent, use_motor_history)
    optim = torch.optim.Adam(model.parameters(), lr=0.012)
    last_losses = []
    for step in range(steps):
        rows = []
        starts = []
        for index in rng.integers(len(episodes), size=32):
            episode = episodes[index]
            start = 0 if rng.random() < 0.25 else int(rng.integers(max(1, len(episode) - WINDOW + 1)))
            starts.append(start)
            row = episode[np.minimum(np.arange(start, start + WINDOW), len(episode) - 1)].copy()
            if rng.random() < 0.5:
                # Reflect the local field and swap the two motor sockets.
                row[:, [1, 4, 5]] *= -1
                row[:, [6, 7]] = row[:, [7, 6]]
                row[:, [10, 11]] = row[:, [11, 10]]
            rows.append(row)
        values = torch.from_numpy(np.stack(rows))
        density = float(rng.choice([0.5, 1, 1, 1.5, 2])) if step >= steps // 3 else 1
        jitter = float(rng.uniform(-0.035, 0.035)) if step >= steps // 3 else 0
        output = model(values[..., :10], density, jitter)
        target = values[..., 10:]
        # A true episode reset is known. Discard the first eight steps of an
        # interior window so the recurrent arm can reconstruct its state.
        score = (torch.arange(WINDOW)[None, :] >= 8) | (torch.tensor(starts)[:, None] == 0)
        weight = torch.where(target.abs().amax(-1) < 0.005, 2.0, 1.0)
        loss = ((output - target).square().mean(-1) * weight * score).sum() / (weight * score).sum()
        optim.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1)
        optim.step()
        if step >= steps - 30:
            last_losses.append(float(loss.detach()))
    exported = model.export(seed)
    exported["training_rmse"] = float(np.sqrt(np.mean(last_losses)))
    return exported


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--steps", type=int, default=540)
    parser.add_argument("--no-motor-history", action="store_true")
    args = parser.parse_args()
    if args.steps < 1:
        parser.error("--steps must be positive")
    torch.set_num_threads(1)
    episodes = [np.asarray(row["frames"], dtype=np.float32) for row in json.loads(
        args.data.read_text(encoding="utf-8")
    )]
    models = []
    for recurrent in (True, False):
        for seed in SEEDS:
            entry = train(episodes, seed, recurrent, args.steps, not args.no_motor_history)
            models.append(entry)
            print(f"{seed} recurrent={recurrent} final RMSE={entry['training_rmse']:.4f}", flush=True)
    with args.out.open("x", encoding="utf-8") as file:
        file.write("/* Generated by sphero/school-motor.py. */\n")
        file.write("(function (root) { const models = ")
        json.dump(models, file, separators=(",", ":"), allow_nan=False)
        file.write(";\nif (typeof module !== 'undefined') module.exports = models;\n")
        file.write("else root.BoltMotorWeights = models;\n})(globalThis);\n")


if __name__ == "__main__":
    main()
