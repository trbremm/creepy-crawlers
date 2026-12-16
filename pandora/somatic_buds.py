"""Frankenbolt genotype/phenotype separation. Offline only."""

import json
from pathlib import Path
import numpy as np
import torch
from .simmer import births, SEED, N
from .opponent import Body, inputs, anatomy, save
from mendel.unary import Unary
from volumes.somatic_buds import Growing

GOAL = "Implement the proposed plan."
MODES = ["fixed", "genome", "tissue", "both"]


def records(h):
    return {
        key: getattr(h, key).cpu().numpy()
        for key in [
            "count",
            "parents",
            "when",
            "lengths",
            "bend",
            "peak",
            "denied",
            "jammed",
            "loops",
        ]
    }


@torch.no_grad()
def screen(path, threshold=1.0):
    K, F, _, _ = anatomy()
    c = Unary(F)
    length, bend = births(c)
    dose = np.load(
        Path(__file__).resolve().parents[1] / "frankenbolt-simmer/trace.npz"
    )["dose"]
    order = np.random.default_rng(SEED + 11).permutation([0, 1] * 48)
    waves = np.concatenate(
        [w * [1, 1 - 2 * o] for w, o in zip(inputs(SEED, 96, False), order)]
    )
    assert len(dose) == len(waves)
    save(
        path / "screen.json",
        dict(
            seed=SEED,
            modes=MODES,
            threshold=threshold,
            source="frankenbolt-simmer/trace.npz",
            exposures=96,
            original_families=N,
        ),
    )
    for j in range(2):
        h = Growing(
            c,
            K,
            F,
            SEED,
            np.repeat(length[:, 0], 4, 0),
            np.repeat(bend[:, j], 4, 0),
            MODES * N,
            "cuda",
            threshold,
        )
        forces = torch.tensor(waves, device="cuda", dtype=torch.float32)
        ones = torch.ones(h.B, device="cuda")
        timeline = []
        for t, (x, d) in enumerate(zip(forces, dose)):
            h.wave(x)
            h.breathe()
            if d > 0:
                h.learn(ones * float(d))
                timeline.append(
                    torch.cat((h.lengths, h.count[:, None]), 1).to(torch.int16)
                )
            if (t + 1) % 1008 == 0:
                print(
                    j,
                    t + 1,
                    h.count.float().mean().item(),
                    h.peak.max().item(),
                    flush=True,
                )
        assert torch.isfinite(h.bend).all() and torch.isfinite(h.x).all()
        assert not h.count.reshape(-1, 4)[:, :2].any()
        assert np.array_equal(
            h.lengths.cpu().numpy().reshape(N, 4, 2)[:, ::2], length[:, :2]
        )
        np.savez_compressed(
            path / f"screen-{j}.npz",
            **records(h),
            timeline=torch.stack(timeline).cpu().numpy(),
            ticks=np.flatnonzero(dose > 0) + 1,
        )
        del h


@torch.no_grad()
def thresholds(path):
    """Exploratory paired sweep, single bend per family, shared fixed feedback."""
    K, F, _, _ = anatomy()
    c = Unary(F)
    length, bend = births(c)
    values = [0.2, 0.35, 0.5, 0.65]
    dose = np.load(
        Path(__file__).resolve().parents[1] / "frankenbolt-simmer/trace.npz"
    )["dose"]
    order = np.random.default_rng(SEED + 11).permutation([0, 1] * 48)
    waves = np.concatenate(
        [w * [1, 1 - 2 * o] for w, o in zip(inputs(SEED, 96, False), order)]
    )
    h = Growing(
        c,
        K,
        F,
        SEED,
        np.repeat(length[:, 0], 4, 0),
        np.repeat(bend[:, 0], 4, 0),
        ["both"] * (4 * N),
        "cuda",
    )
    h.threshold = torch.tensor(values, device="cuda").repeat(N)
    ones = torch.ones(h.B, device="cuda")
    for x, d in zip(torch.tensor(waves, device="cuda", dtype=torch.float32), dose):
        h.wave(x)
        h.breathe()
        if d > 0:
            h.learn(ones * float(d))
    np.savez_compressed(path / "sweep.npz", thresholds=values, **records(h))
    print(h.count.reshape(-1, 4).float().mean(0))


def grow(request, folder):
    if request != GOAL:
        raise ValueError(GOAL)
    torch.set_num_threads(1)
    path = Path(folder)
    path.mkdir(exist_ok=False, parents=True)
    save(
        path / "request.json",
        dict(
            operation="pandora/somatic_buds.py",
            request=request,
            hardware=False,
            plan="Frankenbolt — Genotype, phenotype and inherited deformation",
        ),
    )
    screen(path)
    (path / "sensitivity").mkdir()
    screen(path / "sensitivity", 0.1)
    from . import bud_life, bud_modes, bud_probes, bud_report

    bud_life.lives(path)
    for g in range(4):
        bud_probes.probe_generation(path, g)
        bud_modes.modes(path, g)
    thresholds(path)
    bud_probes.followup(path)
    bud_modes.modes(path / "intermediate", 0)
    bud_report.summary(path)
    return verify(path)


@torch.no_grad()
def verify(folder):
    from . import bud_life, bud_probes

    torch.set_num_threads(1)
    path = Path(folder)
    if bud_probes.read(path / "request.json")["request"] != GOAL:
        raise ValueError("Different developmental request")
    total = 0
    for g in range(4):
        bud_probes.verify_checkpoint(path, g)
        old = bud_probes.previous(path, g)
        h, names = bud_life.restore(path / f"lifetime-{g}.npz", old)
        assert bud_life.inherit(h, names) == bud_probes.read(
            path / f"birth-{g + 1}.json"
        )
        newborn, _ = bud_life.setup(g, old)
        assert not newborn.count.any() and not newborn.x.any()
        if g:
            mask = torch.ones(h.D, dtype=torch.bool)
            mask[h.docks] = False
            assert not newborn.bend[:, mask].any()
        assert torch.equal(h.count, (h.parents >= 0).sum(1))
        assert torch.equal(h.active.sum(1), h.n + 2 * h.count)
        assert torch.equal(h.lengths[~h.genes], newborn.lengths[~h.genes])
        assert not h.count[
            ~h.tissue
            & torch.tensor([m not in ("random", "displaced") for m in h.modes])
        ].any()
        total += int(h.count.sum())
        with np.load(path / f"modes-{g}.npz") as m:
            assert len(m["measurements"]) == h.B + int(h.count.sum())
            assert np.isfinite(m["measurements"]).all()
        with np.load(path / f"events-{g}.npz") as ev:
            assert len(ev["events"]) == int(h.count.sum())
        with np.load(path / f"probe-{g}.npz") as data:
            assert (
                data["names"].tolist() == names
                and data["delays"].tolist() == bud_life.DELAYS
            )
            summary = bud_probes.read(path / "summary.json")["generations"][g]
            np.testing.assert_allclose(
                data["intact"].mean((0, 2, 4)), summary["intact"]
            )
        for area in [path, path / "sensitivity"]:
            with np.load(area / f"screen-{g % 2}.npz") as d:
                assert d["count"].shape == (4 * N,) and np.isfinite(d["bend"]).all()
                assert (d["count"].reshape(-1, 4)[:, :2] == 0).all()
                assert (d["timeline"][-1, :, :2] == d["lengths"]).all()
    bud_probes.verify_checkpoint(path / "intermediate", 0, 16)
    with np.load(path / "intermediate" / "lifetime-0.npz") as data:
        assert np.isclose(data["threshold"].min(), 0.65)
    return dict(
        checkpoints=5, births=4, developed_nodes=total, screen_per_threshold=N * 8
    )
