"""Ordinary moving light, unlabeled development and offline scoring."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path

import numpy as np
import torch

from mendel import chorus
from mozart import phasors
from pandora.ring_fixture import strip, warm
from volumes.sight_chord import Sight

CAL = 128
N = 384


def light(seed, draw, n):
    """Matched counterfactual passes, varying speed, time, size and contrast."""
    rng = np.random.default_rng([seed, draw, 608])
    t = np.arange(48)[None, :, None]
    def pick(a, b):
        return rng.uniform(a, b, (n//2, 1, 1))
    center = (t-pick(19, 28))*pick(.19, .45)
    values = pick(.45, 1.)*np.exp(-.5*((np.arange(-2, 3)-center)/pick(.32, .85))**2)
    return torch.Tensor(np.stack((values, values[..., ::-1]), 1).reshape(n, 48, 5))


def make(seed):
    rings = [strip(7, seed+1000*i, 1.) for i in (1, 2, 3)]
    board = chorus.grow(chorus.write(points=192, seed=seed, arms=["fixed"], fixed_gains=(.85,)))
    starts = [warm(r, 7) for r in rings]
    return rings, starts, board


def develop(parts, seed, mode):
    rings, starts, board = parts
    brain = Sight(rings, [h[:1] for h in starts], board, seed, 1)
    if mode == "fixed":
        return brain
    rng = np.random.default_rng([seed, 81])
    movies = light(seed, 1, 96)[rng.permutation(96)]
    frames = torch.nn.functional.pad(movies, (0, 0, 0, 16)).reshape(-1, 5)
    if mode == "permuted":
        frames = frames[rng.permutation(len(frames))]
    for tick, frame in enumerate(frames):
        brain.hear(brain.see(frame[None], True), True)
        if tick == len(frames)//2:
            saved = brain.save()
        if len(frames)//2 < tick <= len(frames)//2+16:
            if tick == len(frames)//2+1:
                twin = Sight(rings, [h[:1] for h in starts], board, seed, 1)
                twin.restore(saved)
            twin.hear(twin.see(frame[None], True), True)
            assert torch.equal(twin.level, brain.level) and torch.equal(twin.w, brain.w)
            assert torch.equal(twin.terminal, brain.terminal)
    return brain


def probe(x, y):
    """Same Gaussian kernel and penalty for every subset, scoring only."""
    a = x[:CAL]
    dist = torch.cdist(x, a).square()
    k = torch.exp(-dist / dist[:CAL].median().clamp_min(1e-6))
    pred = k[CAL:] @ torch.linalg.solve(k[:CAL]+.02*torch.eye(CAL), y[:CAL])
    return float((.5+.5*pred.sign()*y[CAL:]).mean())


def polarity(level, y):
    sign = (level[:CAL]*y[:CAL]).mean().sign()
    return float((.5+.5*sign*level[CAL:].sign()*y[CAL:]).mean())


def phase_check(history, y):
    """After the run only. Can any permutation of the earlier phase rule work?"""
    z = phasors(history.transpose(1, 2).numpy(), 1/16, blocks=1)[..., 0]
    sign = y.numpy()
    result = {}
    for i, key in enumerate("ABC"):
        v = z[:, i].conj()**2*z[:, (i+1)%3]*z[:, (i+2)%3]
        a, b = [v[:CAL][sign[:CAL] == c].mean() for c in (1, -1)]
        vote = np.sign(abs(v[CAL:]-b)-abs(v[CAL:]-a))
        result["phase_"+key] = float(.5+.5*(vote*sign[CAL:]).mean())
    return result


def test(parts, seed, learned):
    rings, starts, board = parts
    rng = np.random.default_rng([seed, 83])
    h = [s[np.repeat(rng.integers(4, size=N//2), 2)] for s in starts]
    brain = Sight(rings, h, board, seed, N)
    brain.w = learned.w
    brain.terminal = learned.terminal
    movies = light(seed, 2, N)
    during = torch.stack([brain.see(frame) for frame in movies.transpose(0, 1)], 1)
    # Fourth region sees only post-exposure activity, from rest. Weights frozen.
    history = []
    for _ in range(32):
        samples = brain.see(torch.zeros(N, 5))
        brain.hear(samples)
        history.append(samples)
    history = torch.stack(history, 1)
    y = torch.Tensor([1, -1]*(N//2))
    scores = dict(light=probe(movies.flatten(1), y), during=probe(during.flatten(1), y),
                  final_state=probe(brain.region.x, y), terminal=polarity(brain.level, y))
    scores.update(phase_check(history, y))
    # Matched continuity check. This arm can also remember the original input.
    continuous = Sight(rings, h, board, seed, N)
    continuous.terminal = learned.terminal
    for frame in during.transpose(0, 1):
        continuous.hear(frame)
    scores["watching"] = polarity(continuous.level, y)
    for frame in history.transpose(0, 1):
        continuous.hear(frame)
    scores["continuous"] = polarity(continuous.level, y)
    for key in ("A", "B", "C", "AB", "AC", "BC", "ABC"):
        x = history[:, :, ["ABC".index(k) for k in key]].flatten(1)
        scores[key] = probe(x, y)
    for j, name in enumerate(("shuffle_A", "shuffle_B", "shuffle_C", "terminal")):
        x = history.clone()
        if j < 3:
            x[CAL:, :, j] = x[CAL+rng.permutation(N-CAL), :, j]
        reader = Sight(rings, h, board, seed, N)
        reader.terminal = brain.terminal
        for frame in x.transpose(0, 1):
            reader.hear(frame)
        if j == 3:
            torch.testing.assert_close(reader.level, brain.level, rtol=0, atol=0)
        else:
            scores[name] = polarity(reader.level, y)
    return dict(scores=scores, sensory=brain.w.tolist(), terminal=brain.terminal[0].tolist())


@torch.no_grad()
def trial(seed):
    torch.set_num_threads(1)
    parts = make(seed)
    rows = {k:test(parts, seed, develop(parts, seed, k)) for k in ("fixed", "intact", "permuted")}
    print(seed, {k: [round(v["scores"][j], 3) for j in ("ABC", "terminal")]
                 for k,v in rows.items()}, flush=True)
    return dict(seed=seed, rows=rows)


@torch.no_grad()
def replay(folder):
    torch.set_num_threads(1)
    saved = json.loads((folder/"sight.json").read_text(encoding="utf8"))
    checks = []
    for row in saved:
        seed = row["seed"]
        parts = make(seed)
        for mode, old in row["rows"].items():
            frozen = develop(parts, seed, "fixed")
            frozen.w = torch.Tensor(old["sensory"])
            frozen.terminal = torch.Tensor(old["terminal"])
            scores = test(parts, seed, frozen)["scores"]
            for k, v in old["scores"].items():
                if scores[k] != v:
                    raise ValueError((seed, mode, k, v, scores[k]))
            checks.append(dict(seed=seed, mode=mode, scores=scores))
    for mode in ("fixed", "intact", "permuted"):
        trials = [r["scores"] for r in checks if r["mode"] == mode]
        print(mode, {k:round(np.mean([r[k] for r in trials]), 4) for k in trials[0]})
    (folder/"checks.json").write_text(json.dumps(checks, indent=1)+"\n", encoding="utf8")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--replay", action="store_true")
    parser.add_argument("--seeds", nargs="+", type=int, default=list(range(181, 187)))
    args = parser.parse_args(argv)
    if args.replay:
        replay(args.out)
        return
    args.out.mkdir(exist_ok=True, parents=True)
    with ProcessPoolExecutor(max_workers=2) as pool:
        rows = list(pool.map(trial, args.seeds))
    (args.out/"sight.json").write_text(json.dumps(rows, allow_nan=False, indent=1)+"\n", encoding="utf8")


if __name__ == "__main__":
    main()
