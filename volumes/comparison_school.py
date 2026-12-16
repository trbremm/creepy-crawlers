"""Measure > and = from an exact relation and frozen field parts."""

import argparse
from datetime import datetime, timezone
from fractions import Fraction
from itertools import product
import json
from pathlib import Path
import sys

import numpy as np
import torch

from engine import Compiler, Runner, execute


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "library"))
import fieldpart as field
import port

DENSITIES = (0.5, 1, 2, 3)
CLOUDS = (101, 137)
PARTS = (1, 2, 3)
LAYOUTS = ("paired", "split")
SETTLE = 12


def fixtures():
    grid = np.arange(-8, 9) / 4
    anchors = np.arange(-8, 9) / 8
    clean = list(product(grid, repeat=2))
    fine = [(a, a + delta / 128) for a, delta in product(anchors, (-2, -1, 0, 1, 2))]
    wide = [(a, a + delta / 8) for a, delta in product((-2, -1.5, 1.5, 2), (-2, -1, 0, 1, 2))]
    late = [(a, a) for a in anchors]
    return {k: np.array(v) for k, v in (("clean", clean), ("fine", fine), ("wide", wide), ("late_tie", late))}


def create_cloud(part, density, seed):
    return field.CloudStrip([None, part, None], density, np.random.default_rng(seed), sigma=0.05)


def field_values(pairs, layout):
    a, b = torch.as_tensor(pairs.T.copy(), dtype=torch.float32)
    empty = torch.zeros_like(a)
    left = torch.stack((a, empty), dim=-1)
    right = port.turn(torch.stack((b, empty), dim=-1), "half")
    if layout == "paired":
        left = right = (left + right) * 0.5
    fields = torch.stack((left, right), dim=1)
    return torch.cat((fields, -fields), dim=0)


@torch.no_grad()
def signal(cloud, pairs, layout, late=False):
    written = field_values(pairs, layout)
    h = cloud.zeros(len(written))
    if late:
        earlier = field_values(np.repeat([[0.75, -0.75]], len(pairs), axis=0), layout)
        for _ in range(SETTLE):
            h, _ = cloud.step(h, earlier)
    for _ in range(SETTLE):
        h, arrows = cloud.step(h, written)
    positive, negative = arrows[:, 1, 0].split(len(pairs))
    return ((positive - negative) * 0.5).numpy().astype(float)


def fit(part, layout, prefer_margin=False):
    pairs = np.array(list(product(np.arange(-8, 9) / 8, repeat=2)))
    delta = (pairs[:, 0] - pairs[:, 1]).repeat(len(DENSITIES))
    score = np.stack([
        signal(create_cloud(part, density, 201 + slot), pairs, layout)
        for slot, density in enumerate(DENSITIES)
    ], axis=-1).ravel()
    gain = float(np.dot(score, delta) / np.dot(score, score))
    assert gain > 0
    values = np.abs(gain * score)
    ordered = np.unique(values)
    candidates = np.r_[0, (ordered[1:] + ordered[:-1]) * 0.5, ordered[-1]]
    equal = delta == 0
    mistakes = ((values[:, None] <= candidates[None, :]) != equal[:, None])
    # Give true ties and unequal pairs equal weight in the training exam.
    loss = mistakes[equal].mean(axis=0) + mistakes[~equal].mean(axis=0)
    best = np.flatnonzero(loss == loss.min())
    index = int(best[-1] if prefer_margin else best[0])
    return {"gain": gain, "band": float(candidates[index])}


def relation(score, band):
    return np.where(np.abs(score) <= band, 0, np.sign(score)).astype(int)


def exact_checks():
    path = HERE / "examples" / "comparison.json"
    descriptor = json.loads(path.read_text())
    execute(descriptor)
    program = Compiler(descriptor).build()
    runner = Runner.from_program(program)
    values = [Fraction(i, 128) for i in range(-256, 257, 13)] + [Fraction(0), Fraction(2)]
    keys = tuple(program["inputs"])
    for a, b in product(values, repeat=2):
        actual = runner.step([(program["inputs"][key][0], v) for key, v in
                             zip(keys, (a, b, Fraction(1), Fraction(2)), strict=True)],
                             encode_output=False)
        pair = (b, a, 2, 1) if a > b else (a, b, 1, 2)
        assert tuple(actual) == (a > b, a == b, a < b, *pair)
    return len(values) ** 2


def statistics(expected, observed):
    eq = expected == 0
    gt = expected > 0
    return dict(pairs=len(expected), relation_ok=int(np.sum(expected == observed)),
                greater_ok=int(np.sum(gt == (observed > 0))),
                equality_ok=int(np.sum(eq == (observed == 0))),
                ties=int(eq.sum()), ties_ok=int(np.sum(eq & (observed == 0))))


def pair_exam(part, shelf_seed, calibration, cloud_seeds):
    worlds = []
    datasets = fixtures()
    for density, cloud_seed in product(DENSITIES, cloud_seeds):
        cloud = create_cloud(part, density, cloud_seed)
        for layout, name in product(LAYOUTS, (*datasets, "noise")):
            pairs = datasets["fine" if name == "noise" else name]
            score = calibration[layout]["gain"] * signal(cloud, pairs, layout, late=name == "late_tie")
            if name == "noise":
                score += np.random.default_rng(cloud_seed).uniform(-0.002, 0.002, len(score))
            expected = np.sign(pairs[:, 0] - pairs[:, 1]).astype(int)
            modes = ("strict", "band") if layout == "paired" else ("band",)
            for mode in modes:
                band = calibration[layout]["band"] if mode == "band" else 0
                observed = relation(score, band)
                worlds.append(dict(shelf_seed=shelf_seed, density=density, cloud=cloud_seed, layout=layout,
                                   mode=mode, fixture=name, **statistics(expected, observed),
                                   score=score.tolist(), output=observed.tolist()))
    return worlds


def sort_chain(items, greater):
    state = items.copy()
    last_change = 0
    for phase in range(len(state)):
        for i in range(phase % 2, len(state) - 1, 2):
            if greater(state[i][0], state[i + 1][0]):
                state[i], state[i + 1] = state[i + 1], state[i]
                last_change = phase + 1
    return state, last_change


def chain_exam(part, shelf_seed, gain):
    keys = [*list(np.arange(-8, 9) / 4), -1/128, 1/128]
    pairs = np.array(list(product(keys, repeat=2)))
    rows = []
    for density, cloud_seed in product(DENSITIES, CLOUDS):
        cloud = create_cloud(part, density, cloud_seed)
        score = gain * signal(cloud, pairs, "paired")
        decisions = {tuple(pair): value > 0 for pair, value in zip(pairs, score, strict=True)}
        for size in (2, 8, 16, 32, 64):
            rng = np.random.default_rng([cloud_seed, size])
            for draw in range(24):
                values = rng.choice(keys, size=size).tolist()
                if draw % 4 == 0:
                    values.sort(reverse=True)
                items = list(zip(values, range(size)))
                expected = sorted(items, key=lambda x: x[0])
                observed, last = sort_chain(items, lambda a, b: decisions[a, b])
                assert sorted(observed) == sorted(items)
                rows.append(dict(shelf_seed=shelf_seed, density=density, cloud=cloud_seed, size=size, draw=draw,
                                 ordered=observed == expected, no_swaps_ok=items == expected, last_swap=last,
                                 values=values, output_ids=[i for _, i in observed]))
    return rows


def portable(part):
    cloud = create_cloud(part, 1, CLOUDS[0])
    f0, f1 = cloud.fw.transpose(0, 1)
    return dict(
        weights=cloud.W.tolist(), base=cloud.base.tolist(), self_gain=cloud.A.tolist(),
        write_left=f0.tolist(), write_right=f1.tolist(), field=cloud.isf.tolist(),
        read=(cloud.rd[:, 0] * (cloud.sl == 1)).tolist(), alpha=port.ALPHA,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--margin-refinement", action="store_true")
    args = parser.parse_args()
    torch.set_num_threads(1)
    exact = exact_checks()
    rows, chains, models = [], [], []
    for shelf_seed in PARTS:
        part = field.load(f"fsum_L1H3_s{shelf_seed}")
        calibration = {name: fit(part, name, args.margin_refinement and name == "paired") for name in LAYOUTS}
        cloud_seeds = (*CLOUDS, 163, 179) if args.margin_refinement else CLOUDS
        trials = pair_exam(part, shelf_seed, calibration, cloud_seeds)
        rows.extend(trials)
        clean = [r for r in trials if r["layout"] == "paired" and r["mode"] == "strict"
                 and r["fixture"] in ("clean", "fine")]
        if all(r["pairs"] == r["relation_ok"] for r in clean):
            chains.extend(chain_exam(part, shelf_seed, calibration["paired"]["gain"]))
        model = {**portable(part), "seed": shelf_seed, "calibration": calibration}
        models.append(model)
        print(f"shelf seed {shelf_seed}: clean reset {sum(r['relation_ok'] for r in clean)}/{sum(r['pairs'] for r in clean)}",
              flush=True)
    data = dict(exact_pairs=exact, settle=SETTLE, fixtures={k: v.tolist() for k, v in fixtures().items()},
                models=models, pairs=rows, chains=chains)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    path = HERE / "results" / f"comparison_school_{stamp}.json"
    with path.open("x", encoding="utf-8") as file:
        json.dump(data, file, separators=(",", ":"), allow_nan=False)
        file.write("\n")
    print(path, flush=True)


if __name__ == "__main__":
    main()
