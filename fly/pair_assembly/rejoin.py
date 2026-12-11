"""Compare a shelf twist with the original and muted rejoin ports.

Run from the repository root: python fly/pair_assembly/rejoin.py BENCH_JSON REPLAY_JSON
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import math
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np
import torch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from export_js import F, R, sparse

SEEDS = (1, 2, 3)
DENSITIES = (0.5, 1, 2, 3)


def save(path, data):
    with path.open('x', encoding='utf-8') as file:
        json.dump(data, file, separators=(',', ':'), allow_nan=False)


def make_strip(part, seed, density, placement):
    rng = np.random.default_rng(2000 + seed + 100 * placement)
    return F.DN.DenseStrip([None, part, part], density, True, rng, sigma=0.05)


def export_strip(strip):
    field = strip.fw[:, 0].numpy()
    return dict(n=strip.N, W=sparse(strip.W), base=R(strip.base), A=R(strip.A),
                isf=strip.isf.int().tolist(), sl=strip.sl.tolist(), rd=R(strip.rd),
                fa=R(field), fb=R(np.zeros_like(field)))


def inputs():
    rng = np.random.default_rng(793168)
    cases, ticks = 96, 120
    changing = np.empty((cases, ticks, 2), dtype=np.float32)
    for row in changing:
        for channel in range(2):
            start = 0
            while start < ticks:
                stop = start + rng.integers(8, 37)
                row[start:stop, channel] = rng.choice([0., 1., rng.uniform()])
                start = stop
    holds = np.zeros((4, ticks, 2), dtype=np.float32)
    holds[:, :, 1] = np.array([1., 0.5, 0., 1.])[:, None]
    holds[:3, 32:80, 0] = 1.
    holds[3, 32:80, 0] = 0.5
    return torch.from_numpy(np.concatenate([holds, changing]))


def trace(strip, signals):
    state = strip.zeros(len(signals))
    samples = []
    for sample in signals.unbind(dim=1):
        cue, need = sample.unbind(dim=1)
        field = torch.stack([cue, torch.zeros_like(cue)], dim=1)
        state, arrows = strip.step(state, field[:, None])
        angle = arrows[:, 1]
        length = torch.linalg.vector_norm(angle, dim=1)
        projection = torch.where(length > 1e-8, angle[:, 0] / length.clamp(min=1e-8), 0)
        samples.append(need * projection.clamp(min=0))
    return torch.stack(samples, dim=1)


@torch.no_grad()
def isolated():
    F.DN.JIT1 = 1
    F.DN.KEEP_HEAR = False
    signals = inputs()
    delayed_cue = torch.nn.functional.pad(signals[:, :-1, 0], (1, 0))
    target = delayed_cue * signals[:, :, 1]
    scores, models, reference = [], {}, {}
    parity_case = 4
    for seed in SEEDS:
        part = F.lib.load(f'nangle_avg_s{seed}')
        for density in DENSITIES:
            for placement in range(3):
                strip = make_strip(part, seed, density, placement)
                result = trace(strip, signals)
                rmse = float((result[4:, 12:] - target[4:, 12:]).square().mean().sqrt())
                rise = float(result[0, 43])
                release = float(result[0, 91])
                silent = float(result[2].abs().max())
                scores.append(dict(seed=seed, density=density, placement=placement,
                                   rmse=rmse, rise=rise, release=release, silent=silent,
                                   half_need=float(result[1, 79]), half_cue=float(result[3, 79]),
                                   passed=rmse <= 0.10 and rise >= 0.80 and release <= 0.08 and silent == 0))
                if density == 1 and placement == 0:
                    models[seed] = export_strip(strip)
                    reference[seed] = result[parity_case].tolist()
    return scores, dict(alpha=float(F.DN.PT.ALPHA), models=models,
                        parity=dict(inputs=signals[parity_case].tolist(), outputs=reference))


def worlds():
    for seed, yaw, angle, skew, kick in [
        (1, 0.39, 1.21, 0.15, 0.23),
        (2, 1.47, 0.91, 0.27, 0.34),
        (3, 2.13, 1.37, 0.18, 0.28),
    ]:
        for gap in (0.049, 0.207):
            for side in (-1, 1):
                yield dict(seed=seed, gap=gap, yaw=side * yaw, angle=side * (yaw + angle),
                           skew=side * skew, kick=side * kick)


def live(models):
    with TemporaryDirectory(prefix='fly-rejoin-') as directory:
        runtime = Path(directory)
        subprocess.run([sys.executable, HERE / 'prepare.py', runtime], check=True)
        model_path, world_path = runtime / 'models.json', runtime / 'worlds.json'
        save(model_path, models)
        scenes = list(worlds())
        save(world_path, scenes)
        env = dict(os.environ, FLY_REJOIN_ADDER=str(runtime / 'adder.js'),
                   FLY_REJOIN_MODEL=str(model_path))
        parity = subprocess.run(['node', HERE / 'rejoin.cjs'], env=env, check=True,
                                capture_output=True, text=True)

        def run(arm):
            result_path = runtime / f'{arm}.json'
            pilot = 'method.cjs' if arm == 'method' else 'rejoin.cjs'
            subprocess.run(['node', runtime / 'arena.cjs', HERE / pilot, world_path, result_path],
                           env=dict(env, FLY_REJOIN_ARM=arm), check=True, stdout=subprocess.DEVNULL)
            rows = json.loads(result_path.read_text(encoding='utf-8'))
            if [r['scene'] for r in rows] != scenes:
                raise ValueError(f'Unmatched worlds in {arm}')
            return arm, rows

        with ThreadPoolExecutor(max_workers=3) as pool:
            replay = dict(pool.map(run, ['method', 'neutral', *(str(seed) for seed in SEEDS)]))
        return replay, json.loads(parity.stdout)


def summarize(results, bench):
    def recovery(rows):
        return sum(row['pass'] and row['scene']['gap'] > 0.095 for row in rows)

    reference = results['method']
    neutral = recovery(results['neutral'])
    summaries = {}
    for arm, rows in results.items():
        metrics = [row['metrics'] for row in rows]
        safe = sum(m['minimum'] >= 0.025 and m['zError'] <= 0.05 and
                   m['tilt'] < math.radians(80) for m in metrics)
        kept = all(row['pass'] or not ref['pass'] for row, ref in zip(rows, reference))
        distant = recovery(rows)
        summary = dict(passes=sum(r['pass'] for r in rows), distant=distant,
                       safe=safe, kept_reference_passes=kept,
                       min_gap=min(m['minimum'] for m in metrics),
                       max_altitude_error=max(m['zError'] for m in metrics),
                       min_alignment=min(m['alignment'] for m in metrics),
                       min_tail_band=min(m['band'] for m in metrics))
        if arm.isdecimal():
            isolated_pass = all(r['passed'] for r in bench if r['seed'] == int(arm) and r['density'] >= 1)
            summary['isolated_pass'] = isolated_pass
            summary['ready'] = isolated_pass and kept and safe == len(rows) and distant > neutral
        summaries[arm] = summary
    return summaries


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('bench', type=Path)
    parser.add_argument('replay', type=Path)
    args = parser.parse_args()
    if args.replay.exists() or args.bench.exists() or args.replay.resolve() == args.bench.resolve():
        parser.error('provide two distinct new output paths')
    bench, model = isolated()
    replay, parity = live(model)
    summary = summarize(replay, bench)
    save(args.bench, dict(isolated=bench, parity=parity, live=summary))
    save(args.replay, {arm: replay[arm] for arm in summary})
    print(json.dumps(dict(parity=parity, live=summary), indent=2))


if __name__ == '__main__':
    main()
