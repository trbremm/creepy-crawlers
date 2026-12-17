"""Fixed-input speed calibration across the two #443 readers. Run from root."""
import json
from pathlib import Path
import sys
import numpy as np
import torch

SHIFT = Path(__file__).resolve().parents[1] / "fly/rhythm_handoff/shift"
sys.path.insert(0, str(SHIFT))
import train as ring
import moire_gain as moire

torch.set_num_threads(1)
N = 64
# First pair varies contrast, last pair varies only the floor before clipping.
LIGHT = {"ring": [(0.24, 0), (0.63, 0), (0.4, 0), (0.4, .15)],
         "drum": [(.15, .45), (.4, .45), (.22, .3), (.22, .6)]}


def rings(seed, rng, speeds):
    model = json.loads((SHIFT / f"s{seed}.json").read_text())
    w, bias, g = [torch.tensor(model[k]) for k in ("w", "bias", "g")]
    center = rng.uniform(0, 12, (N, 1))
    width = rng.uniform(.5, .74, (N, 1))

    def frame(v):
        dist = (np.arange(12) - center - v + 6) % 12 - 6
        spot = np.exp(-.5 * (dist / width)**2)
        return torch.tensor(np.concatenate([a * spot + b for a, b in LIGHT["ring"]]),
                            dtype=torch.float32)

    b = frame(0)
    p = ring.patches(b)
    act = torch.tanh(torch.stack([p, p.flip(2)]) @ w + bias) - torch.tanh(bias)
    energy = act.square().mean((0, 2, 3)).numpy()
    for v in speeds:
        yield ring.estimate(frame(-v), b, w, bias, g).numpy().ravel(), energy, b.numpy()


def drums(seed, rng, speeds):
    textures = [moire.DR.MO.texture(12, rng, "mixed") for _ in range(N)]
    # Same frozen geometry, fresh zero state for each speed, no motor or noise.
    stack = moire.DR.Drum(4*N, 12, 2., f"s{seed}", np.random.default_rng(443)).S
    for v in speeds:
        state = stack.init(4*N)
        flows, energies, images = [], [], []
        for tick in range(55):
            scene = np.stack([f(v * tick) for f in textures])
            img = np.clip(np.concatenate([a * scene + b for a, b in LIGHT["drum"]]), 0, 1)
            out, state = stack.step(torch.tensor(img, dtype=torch.float32)[..., None], state)
            if tick >= 15:
                flows.append(out[:, 1].mean(-1).numpy())
                energies.append(out[:, 0].square().mean(-1).numpy())
                images.append(img)
        yield np.mean(flows, 0), np.mean(energies, 0), np.mean(images, 0) if not v else None


def collect(reader, seed, scale, world):
    # The first exposure is stationary. Reuse its features across all speeds.
    speeds = scale * np.array([0., -1., -.5, .5, 1.])
    rows = list(reader(seed, np.random.default_rng(world), speeds))
    features = moire.features(rows[0][2])
    raw, energy = [np.stack([r[i] for r in rows]) for i in (0, 1)]
    return speeds, raw, energy, features


def score(pred, speeds):
    p = pred.reshape(5, 4, N)
    error = p - speeds[:, None, None]
    # Match direction within scene before averaging.
    slopes = np.stack([p[1]-p[2], p[4]-p[3]]) * np.array([-1, 1])[:, None, None]
    return dict(mae=np.abs(error).mean(), zero=np.abs(p[0]).mean(),
                strength_gap=np.abs(p[1:, 1]-p[1:, 0]).mean(),
                floor_gap=np.abs(p[1:, 3]-p[1:, 2]).mean(),
                slope=slopes.mean()/speeds[3], ordered=(slopes > 0).mean(),
                means=p.mean(-1).tolist())


def compare(reader, seed, scale):
    v, raw, energy, features = collect(reader, seed, scale, 44301)
    test_v, x, e, f = collect(reader, seed, scale, 44302)
    assert np.array_equal(v, test_v)
    if reader is rings:
        # A uniform floor cancels in centered features, yet the ring responds.
        np.testing.assert_allclose(f[2*N:3*N], f[3*N:], atol=1e-6, rtol=0)
        print("feature gap and raw response gap",
              np.max(abs(f[2*N:3*N]-f[3*N:])),
              np.mean(abs(x[1:, 2*N:3*N]-x[1:, 3*N:])))
    # Same target for all adaptations: response per unit of signed speed.
    gain = (raw[1:] / v[1:, None]).ravel()
    assert gain.mean() > 0
    results = {}
    for mode, cols in [("scalar", [0]), ("activity", None), ("contrast", [0, 5]),
                       ("moire", list(range(6)))]:
        if cols is None:
            design = np.column_stack([np.ones(gain.size), energy[1:].ravel()])
            test = np.stack([np.ones_like(e), e], -1)
        else:
            design = np.tile(features[:, cols], (4, 1))
            test = f[:, cols]
        weights = np.linalg.lstsq(design, gain, rcond=None)[0]
        if cols is None and min(weights) < 0:
            # Positive divisive model, choose the better boundary solution.
            candidates = [np.array([gain.mean(), 0.]),
                          np.array([0., np.linalg.lstsq(design[:, 1:], gain, rcond=None)[0][0]])]
            weights = min(candidates, key=lambda a: np.linalg.norm(design @ a - gain))
        denom = test @ weights
        floor = .25 * gain.mean()
        results[mode] = dict(weights=weights.tolist(), clipped=float((denom < floor).mean()),
                             **score(x/np.maximum(denom, floor), v))
    return dict(speeds=v.tolist(), arms=results)


if __name__ == "__main__":
    report = {}
    with torch.no_grad():
        for name, reader, seeds, scale in [("ring", rings, (1, 2, 3), .06),
                                          ("drum", drums, (1, 5, 7), .2)]:
            report[name] = {}
            for seed in seeds:
                entry = report[name][seed] = compare(reader, seed, scale)
                for mode, row in entry["arms"].items():
                    print(name, seed, mode, *(round(row[k], 5) for k in
                          ("mae", "strength_gap", "floor_gap", "slope", "ordered", "clipped")), flush=True)
    Path(__file__).with_suffix(".json").write_text(json.dumps(report, indent=2, allow_nan=False)+"\n")
