"""School one shared gate and distance filter for downward tree routing."""

import argparse
import json
from pathlib import Path

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

from geom import dist, frames, place
from router_probe import address_labels

COPIES = (1, 2, 4, 6)  # Relative to two emitter points per socket at 1x.


def layout(depth, geometry, copies, seed, reach=1.0, use_phase=True, cone=None, *, bend=None):
    tree, layers = frames(depth, 0.7, 1.0, geometry)
    if bend is not None:
        from geom import hyp_rot, hyp_fwd
        bend = np.asarray(bend, dtype=float)
        if geometry != "hyp" or bend.shape != (len(tree)//2,) or not np.isfinite(bend).all():
            raise ValueError("Expected one finite hinge angle per hyperbolic fork")
        # A rigid fork turns relative to the parent sockets. Descendants
        # inherit its changed frame, with the original geodesic edge length.
        forward = hyp_fwd(1.)
        for i,angle in enumerate(bend):
            for side,offset in enumerate((.7,-.7)):
                tree[2*i+1+side] = tree[i] @ (hyp_rot(offset+angle) @ forward)
    centers = place(tree, geometry, np.array([0j]))[:, 0]
    motif, _ = frames(1, 0.7, reach, geometry)
    offsets = place(motif, geometry, np.array([0j]))[1:, 0]
    rng = np.random.default_rng(seed)
    def jitter(count):
        return rng.uniform(0, 0.05, count) * np.exp(2j * np.pi * rng.random(count))

    receivers = np.concatenate([
        place([frame], geometry, jitter(1))[0] for frame in tree[1:]
    ])
    parents = tree[: len(tree) // 2]
    emitter_jitter = jitter(copies)
    sockets = place(parents, geometry, (offsets[:, None] + emitter_jitter).ravel())
    distances = dist(geometry, receivers[:, None], sockets.ravel()[None, :])
    if cone is not None:
        # A second point sets the emission axis. Use the hyperbolic cosine
        # rule on the receiver, emitter and axis point, with no phase input.
        if geometry != "hyp":
            raise ValueError("the directional socket currently uses hyperbolic angles")
        forward, _ = frames(1, 0.7, reach + 0.12, geometry)
        axis_offsets = place(forward, geometry, np.array([0j]))[1:, 0]
        tips = place(parents, geometry, (axis_offsets[:, None] + emitter_jitter).ravel()).ravel()
        axis_length = dist(geometry, sockets.ravel(), tips)
        tip_distance = dist(geometry, receivers[:, None], tips[None, :])
        dot = np.cosh(distances) * np.cosh(axis_length) - np.cosh(tip_distance)
        normalizer = np.sinh(distances) * np.sinh(axis_length)
        in_cone = dot >= np.cos(np.deg2rad(cone)) * normalizer
        distances = np.where(in_cone, distances, np.inf)
    phases = np.asarray(layers) % 3
    phase_ok = (phases[1:, None] - np.repeat(phases[: len(tree) // 2], 2 * copies)) % 3 == 1
    if use_phase:
        distances = np.where(phase_ok, distances, np.inf)
    return centers, torch.tensor(distances, dtype=torch.float32)


class Router(nn.Module):
    def __init__(self):
        super().__init__()
        self.gate = nn.Parameter(0.2 * torch.randn(3))
        self.radius = nn.Parameter(torch.tensor(0.25) + 0.03 * torch.randn(()))
        self.read_bias = nn.Parameter(torch.tensor(-3.0))
        self.read_gain = nn.Parameter(torch.tensor(8.0))

    def links(self, distances, copies):
        weights = torch.sigmoid(32 * (self.radius - distances))
        return weights.reshape(len(distances), -1, copies).mean(dim=-1).T

    def logits(self, state, labels, links):
        matches = (labels[..., None] == torch.arange(2)).float()
        activity = state[:, :labels.shape[1], None]
        gate = torch.sigmoid(self.gate[0] + self.gate[1] * activity + self.gate[2] * matches)
        return self.read_bias + self.read_gain * (gate.flatten(1) @ links)

    def tick(self, state, labels, links):
        return torch.cat((torch.ones_like(state[:, :1]), self.logits(state, labels, links).sigmoid()), dim=1)


def train(geometry, seed, reaches=(1.0,), use_phase=True):
    torch.manual_seed(seed)
    model = Router()
    optimizer = torch.optim.Adam(model.parameters(), lr=0.025)
    placements = [
        (layout(3, geometry, copies, seed * 10 + index, reach, use_phase)[1], copies)
        for index in range(3) for copies in COPIES for reach in reaches
    ]
    for step in range(800):
        distances, copies = placements[step % len(placements)]
        labels = torch.randint(0, 2, (64, 7))
        state = torch.randint(0, 2, (64, 15)).float()
        wanted = (state[:, :7, None] * (labels[..., None] == torch.arange(2))).flatten(1)
        loss = F.binary_cross_entropy_with_logits(
            model.logits(state, labels, model.links(distances, copies)), wanted
        )
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
    return model


def live_labels(depth, seed):
    labels = address_labels(depth)
    varied = np.random.default_rng(seed).integers(0, 2, labels.shape)
    for address in range(len(labels)):
        node = 0
        for _ in range(depth):
            bit = labels[address, node]
            varied[address, node] = bit
            node = 2 * node + 1 + bit
    return torch.as_tensor(labels), torch.as_tensor(varied)


def settle(model, state, labels, links, ticks):
    for _ in range(ticks):
        state = model.tick(state, labels, links)
    return state


@torch.no_grad()
def score(model, depth, geometry, copies, seed, reach=1.0, *, placement=None, use_phase=True, cone=None):
    placement = 1000 + seed if placement is None else placement
    _, distances = layout(depth, geometry, copies, placement, reach, use_phase, cone)
    links = model.links(distances, copies)
    labels, varied = live_labels(depth, 1000 + placement)
    leaves = len(labels)
    initial = torch.zeros(leaves, 2 * leaves - 1)
    fresh = settle(model, initial, labels, links, depth + 1)
    wanted = torch.eye(leaves, dtype=torch.bool)
    # Exhaust at eight leaves. At larger sizes, change every address to four
    # others, including the opposite branch and its immediate neighbor.
    if depth == 3:
        old, new = torch.where(~wanted)
    else:
        old = torch.arange(leaves).repeat_interleave(4)
        new = old ^ torch.tensor([1, 3, leaves // 2, leaves - 1]).repeat(leaves)
    changed = settle(model, fresh[old], varied[new], links, depth)
    return dict(
        geometry=geometry, seed=seed, leaves=leaves, density=copies / 2, reach=reach,
        placement=placement, phase=use_phase,
        fresh=int(((fresh[:, -leaves:] > 0.5) == wanted).all(dim=1).sum()),
        changed=int(((changed[:, -leaves:] > 0.5) == wanted[new]).all(dim=1).sum()),
        changes=len(old),
    )


@torch.no_grad()
def replay(model, geometry, use_phase, *, reach=1.0, cone=None, placement=1001):
    centers, distances = layout(3, geometry, 2, placement, reach, use_phase, cone)
    links = model.links(distances, 2)
    labels, varied = live_labels(3, 1000 + placement)
    blank = torch.zeros(1, 15)
    settled = settle(model, blank.expand(8, -1), labels, links, 4)
    bit_weights = 1 << torch.arange(15)
    traces = []
    for index, start in enumerate(torch.cat((settled, blank))):
        state = start.expand(8, -1)
        ticks = [((state > 0.5).long() @ bit_weights).tolist()]
        for _ in range(4):
            state = model.tick(state, labels if index == 8 else varied, links)
            ticks.append(((state > 0.5).long() @ bit_weights).tolist())
        traces.append(np.asarray(ticks).T.tolist())
    dominant_parents = (links.argmax(dim=0) // 2).tolist()
    return dict(points=list(zip(centers.real.tolist(), centers.imag.tolist())),
                parents=dominant_parents, traces=traces)


def compare_phase(checkpoint):
    weights = json.loads(checkpoint.read_text(encoding="utf-8"))["weights"]
    checks = []
    for seed in (1, 2, 3):
        model = Router()
        model.load_state_dict({key: torch.tensor(value) for key, value in weights[f"hyp:{seed}"].items()})
        checks.extend(
            score(model, 7, "hyp", copies, seed, reach, placement=placement, use_phase=phase)
            for placement in (3411, 3412, 3413) for reach in (1.0, 0.75)
            for copies in (2, 6) for phase in (True, False)
        )
    return dict(checks=checks)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--replay", type=Path)
    curriculum = parser.add_mutually_exclusive_group()
    curriculum.add_argument("--mixed-reach", action="store_true", help="train the curved arm on three socket reaches")
    curriculum.add_argument("--phase-free", action="store_true", help="train without phase labels at shorter socket reaches")
    parser.add_argument("--phase-check", type=Path, help="compare phase masks using mixed-reach results")
    args = parser.parse_args()
    torch.set_num_threads(1)
    if args.phase_check:
        with args.output.open("x", encoding="utf-8") as output:
            json.dump(compare_phase(args.phase_check), output, indent=2)
            output.write("\n")
        return
    reaches = (1.0,)
    if args.mixed_reach:
        reaches = (0.75, 0.875, 1.0)
    if args.phase_free:
        reaches = (0.625, 0.75, 1.0)
    use_phase = not args.phase_free
    geometries = ("hyp",) if len(reaches) > 1 else ("hyp", "flat")
    models = {(geo, seed): train(geo, seed, reaches, use_phase) for geo in geometries for seed in (1, 2, 3)}
    checks = [
        score(model, depth, geo, copies, seed, use_phase=use_phase)
        for (geo, seed), model in models.items()
        for depth in (3, 5, 7) for copies in COPIES
    ]
    nominal = [row for row in checks if row["geometry"] == "hyp" and row["density"] == 1]
    if len(reaches) > 1:
        checks.extend(
            score(model, 7, geo, copies, seed, reach, use_phase=use_phase)
            for (geo, seed), model in models.items()
            for reach in (0.75, 0.625, 0.5, 0.25, 0.0) for copies in COPIES
        )
    elif all(row["fresh"] == row["leaves"] and row["changed"] == row["changes"] for row in nominal):
        checks.extend(
            score(models["hyp", seed], 7, "hyp", 2, seed, reach)
            for reach in (0.75, 0.5, 0.25, 0.0) for seed in (1, 2, 3)
        )
    weights = {
        f"{geo}:{seed}": {key: value.tolist() for key, value in model.state_dict().items()}
        for (geo, seed), model in models.items()
    }
    with args.output.open("x", encoding="utf-8") as output:
        json.dump(dict(checks=checks, weights=weights), output, indent=2)
        output.write("\n")
    if args.replay:
        data = {geo: replay(models[geo, 1], geo, use_phase) for geo in geometries}
        with args.replay.open("x", encoding="utf-8") as output:
            output.write("// Generated by ribbon/tree/router_school.py --replay\n")
            output.write("const routerSchoolReplay = " + json.dumps(data, separators=(",", ":")) + ";\n")


if __name__ == "__main__":
    main()
