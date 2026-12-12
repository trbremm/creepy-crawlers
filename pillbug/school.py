"""School the pillbug's separate field ports and export their frozen coefficients."""
import argparse
import json
import math
from pathlib import Path

import torch
from torch import nn

ROOT = Path(__file__).resolve().parents[1]
SEEDS = (1, 2, 3)
DENSITIES = (8, 16, 32, 48)
HARMONICS = 6


def basis(theta):
    angles = theta[:, None] * torch.arange(1, HARMONICS + 1)
    return torch.cat((torch.ones_like(angles[:, :1]), angles.cos(), angles.sin()), dim=1)


class Cell(nn.Module):
    """Two nearby hidden rings and a dipole output with a fixed spatial readout."""

    def __init__(self, inputs, outputs):
        super().__init__()
        modes = 2 * HARMONICS + 1
        self.incoming = nn.Parameter(0.35 * torch.randn(2, modes, inputs + 1))
        self.outgoing = nn.Parameter(0.30 * torch.randn(2, modes, outputs))

    def forward(self, cue, sites):
        incoming = sites @ self.incoming
        outgoing = sites @ self.outgoing
        state = (cue @ incoming[:, :, :-1].transpose(1, 2) + incoming[:, :, -1].unsqueeze(1)).tanh()
        # The cosine on the output ring writes the dipole. Its fixed first
        # harmonic readout recovers this amplitude exactly at even angles.
        return (state @ outgoing).mean(dim=0) / sites.shape[0]


def clamp(x):
    return x.clamp(0, 1)


def examples(name, cue):
    a, b, *rest = cue.T
    if name == 'seek':
        # a = shelter intensity, b = exposure need, last = cover contact
        cover, = rest
        target = clamp((1.10 - a) / 0.32) * (0.53 + 0.47 * b) * (1 - cover)
        return target[:, None]
    if name == 'roll':
        # a = intensity, b = need, remaining = depleted reserve, tip mean, contact
        spent, tips, contact = rest
        target = clamp((0.81 - a) / 0.34) * (0.44 + 0.43 * b + 0.20 * spent)
        return (target * (1 - clamp(2.2 * tips + 1.4 * contact)))[:, None]
    if name == 'shell':
        # a = roll desire, b = shell closure, last = sensed speed / 0.9
        speed, = rest
        intention = (8 * (a + 0.13 * b - 0.67)).tanh()
        moving_closed = b.square() * torch.sigmoid(39 * (speed - 0.099))
        target = intention * (1 - moving_closed) + 0.74 * moving_closed
        return target[:, None]
    if name == 'drive':
        # a = roll desire, b = shelter desire
        return (0.81 * clamp((a - 0.55) / 0.14) * clamp(1.7 * b))[:, None]
    if name == 'avoid':
        # The target is a change in the reflex's own signed state.
        previous, oscillator = rest
        activity = clamp(5 * (torch.maximum(a, b) - 0.028))
        away = (10 * (b - a) + 4.2 * previous + 0.45 * oscillator).tanh()
        change = -0.028 * previous + 0.17 * activity * (away - previous)
        return (6 * change)[:, None]
    # a and b are the oscillator projection, then reflected angle/pi.
    angle, = rest
    angle = math.pi * angle
    stride = (angle.cos().clamp(min=0) - 0.85 * angle).clamp(-1, 1)
    swing = 0.49 * stride * a
    lift = 0.08 + 0.64 * torch.sigmoid(-12 * (b * math.cos(0.8) + a * math.sin(0.8)))
    return torch.stack((swing, lift), dim=1)


def inputs(name, n, generator):
    cue = torch.rand(n, {'seek': 3, 'roll': 5, 'shell': 3, 'drive': 2, 'leg': 3, 'avoid': 4}[name], generator=generator)
    if name == 'leg':
        phase = cue[:, 0] * (2 * math.pi)
        cue = torch.stack((phase.cos(), phase.sin(), 2 * cue[:, 2] - 1), dim=1)
    if name == 'avoid':
        pressure = cue[:, :2]
        cue[:, :2] = clamp((pressure - 0.28) / 0.72).square()
        cue[:, 2:] = 2 * cue[:, 2:] - 1
    if name == 'seek':
        cue[:, 2] = (cue[:, 2] > 0.65).float()
    if name == 'roll':
        # Include genuinely quiet receptors and one-tip contact as well as blends.
        rough = cue[:, 3:]
        cue[:, 3:] = torch.where(rough < 0.45, 0, (rough - 0.45) / 0.55)
    if name == 'shell':
        # Oversample near mechanical stops and the braking band.
        cue[:, 1] = torch.where(cue[:, 1] < 0.3, 0, torch.where(cue[:, 1] > 0.7, 1, (cue[:, 1] - 0.3) / 0.4))
        cue[:, 2] = torch.where(cue[:, 2] < 0.5, 0.42 * cue[:, 2], (2 * cue[:, 2] - 1).square())
    return cue


def grid(count, generator, jitter=0.05):
    angles = torch.arange(count) * (2 * math.pi / count)
    return basis(angles + torch.rand((), generator=generator) * (2 * math.pi)
                 + jitter * torch.randn(count, generator=generator))


def school(name, seed, steps):
    torch.manual_seed(seed)
    rng = torch.Generator().manual_seed(seed + 401)
    holdout = torch.Generator().manual_seed(seed + 4100)
    cue = inputs(name, 2048, holdout)
    target = examples(name, cue)
    model = Cell(cue.shape[1], target.shape[1])
    opt = torch.optim.Adam(model.parameters(), lr=0.009)
    for step in range(steps):
        batch = inputs(name, 192, rng)
        sites = grid(DENSITIES[step % len(DENSITIES)], rng)
        error = model(batch, sites) - examples(name, batch)
        opt.zero_grad()
        loss = error.square()
        if name == 'shell':
            # The braking band at the closed stop is the handoff the live body uses.
            closed = batch[:, 1] > 0.98
            braking_band = (batch[:, 2] > 0.065) & (batch[:, 2] < 0.25)
            loss = loss * (1 + 12 * (closed & braking_band))[:, None]
        loss.mean().backward()
        opt.step()
        if step == steps * 3 // 4:
            opt.param_groups[0]['lr'] *= 0.30
    with torch.no_grad():
        rmse = [[round(x, 5) for x in (model(cue, grid(n, holdout, jitter=0)) - target)
                 .square().mean(dim=0).sqrt().tolist()] for n in DENSITIES]
    checkpoint = {key: value.detach().tolist() for key, value in model.named_parameters()}
    return checkpoint, rmse


def main():
    torch.set_num_threads(1)
    steps = 4300
    names = ('seek', 'roll', 'shell', 'drive', 'leg', 'avoid')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--ports', nargs='+', choices=names, default=names)
    requested = parser.parse_args().ports
    export = ROOT / 'docs/pillbug/checkpoints.mjs'
    report = ROOT / 'pillbug/school-results.json'
    if set(requested) == set(names):
        checkpoints, scores = [{} for _ in SEEDS], [{} for _ in SEEDS]
    else:
        checkpoints = json.loads(export.read_text(encoding='utf-8').split('checkpoints = ', 1)[1].rstrip().removesuffix(';'))
        scores = json.loads(report.read_text(encoding='utf-8'))['rmse']
    for seed, cells, score in zip(SEEDS, checkpoints, scores):
        for name in requested:
            cells[name], score[name] = school(name, seed, steps)
            print(seed, name, score[name], flush=True)
    payload = json.dumps(checkpoints, separators=(',', ':'))
    export.write_text(
        '// Generated by pillbug/school.py. Seeds 1, 2 and 3.\nexport const checkpoints = ' + payload + ';\n',
        encoding='utf-8',
    )
    report.write_text(json.dumps({
        'seeds': SEEDS, 'steps': steps, 'points_per_ring': DENSITIES, 'rmse': scores,
    }, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
