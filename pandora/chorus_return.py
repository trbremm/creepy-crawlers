"""Run python -m pandora.chorus_return with OPENBLAS_NUM_THREADS=1."""
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import numpy as np
from mendel import chorus
from volumes import chorus_slow as slow
from volumes.chorus_outer import calibrate
from volumes.chorus_return import Boundary

H = 8192
OUT = Path(__file__).resolve().parents[1] / "chorus-arrow" / "return.json"
WINDOWS = dict(before=(1024, H), crossing=(H, H+256),
               old_order=(H, H+181), new_order=(H+181, H+256),
               settling=(H+256, H+1024), after=(H+1024, 2*H))


def setup(seed, reverse):
    board = chorus.grow(chorus.write(points=600, seed=seed, arms=["fixed"]))
    ports = np.random.default_rng([seed, 92]).standard_normal((2, 600)) / np.sqrt(2)
    order = [reverse, 1-reverse]
    cal = slow.signals(board, 3, 4096, (1, 16))[order]
    # One common scale from the known unit second moments, independent of future signs.
    ports *= .6 / np.sqrt(np.mean(np.sum(ports**2, axis=0)))
    return board, ports, calibrate(cal)[-1]


def run(recipe, reverse, draw, arm, tape=None, record=False):
    b, ports, load = recipe
    cell = Boundary(*recipe)
    seed = b["card"]["seed"]
    sig = slow.signals(b, draw, 2*H, (1, 16))
    samples = sig[[reverse, 1-reverse]]
    samples[:, H:] = samples[::-1, H:].copy()
    rng = np.random.default_rng([seed, draw, 93])
    states = np.empty((2*H, len(b["readout"])), np.float32)
    trace = np.empty((2*H, 7))
    recording = np.empty((2*H, len(cell.x))) if record else None
    for t, sample in enumerate(samples.T):
        if record:
            recording[t] = np.abs(cell.x)
        gain, drive = cell.step(sample, b["card"]["noise"] * rng.standard_normal(len(cell.x)),
                                arm, None if tape is None else tape[t])
        states[t] = cell.x[b["readout"]]
        trace[t] = (*gain.mean(1), gain.min(), gain.max(), drive @ drive / len(drive),
                    cell.x @ cell.x / len(cell.x), np.mean(np.abs(cell.x) > .99))
    if not np.isfinite(trace).all():
        raise ValueError("unstable")
    return (states, sig, trace), recording


def targets(sig):
    return np.column_stack([np.roll(sig[0], k) for k in range(1, 21)] +
                           [np.roll(sig[0], 32)] + [np.roll(sig[1], k) for k in (16, 32)])


def score(train, test, reverse):
    X, T = [np.column_stack((r[0], np.ones(2*H))) for r in (train, test)]
    y, target = targets(train[1]), targets(test[1])
    pred = np.empty_like(target)
    delays = np.array([*range(1, 21), 32, 16, 32])
    for start in (0, H):
        fit = slice(start+1024, start+H)
        A = X[fit].T @ X[fit]
        A += 1e-4 * np.trace(A) / len(A) * np.eye(len(A))
        beta = np.linalg.solve(A, X[fit].T @ y[fit])
        # Each column changes readers only once its target entered the new port.
        for j, delay in enumerate(delays):
            s = slice(H+delay, None) if start else slice(None, H+delay)
            pred[s, j] = T[s] @ beta[:, j]
    trace = test[2]
    g = trace[H:, :2]
    changed = g[:, reverse] > g[:, 1-reverse]
    row = dict(first=int(changed.argmax()+1) if changed.any() else None,
               permanent=int(np.flatnonzero(~changed)[-1]+2) if changed[-1] and not changed.all()
               else (1 if changed.all() else None),
               exchange={i: trace[H+i-1, :2].tolist() for i in (0, 1, 16, 32, 181, 182, 256, 1024)})
    for name, (a, z) in WINDOWS.items():
        p, q = pred[a:z], target[a:z]
        pc, qc = p-p.mean(0), q-q.mean(0)
        r2 = (pc*qc).sum(0)**2 / ((pc*pc).sum(0)*(qc*qc).sum(0)+1e-12)
        v = trace[a:z]
        row[name] = dict(fast=sum(r2[:20]), fast16=r2[15], fast32=r2[20], pulse16=r2[-2], pulse32=r2[-1],
                         events=int(np.count_nonzero(q[:, -1])),
                         signs=((p[:, -2:]*q[:, -2:]) > 0).sum(0).tolist(),
                         gain=v[:, :2].mean(0).tolist(), bounds=[v[:, 2].min(), v[:, 3].max()],
                         drive=np.sqrt(v[:, 4].mean()), rms=np.sqrt(v[:, 5].mean()),
                         saturated=v[:, 6].mean())
    return row


def trial(job):
    seed, reverse = job
    recipe = setup(seed, reverse)
    runs = {k: [] for k in ("frozen", "input", "live", "mismatch", "constant")}
    for d in (1, 2):
        for arm in ("frozen", "input"):
            runs[arm].append(run(recipe, reverse, d, arm)[0])
        live, tape = run(recipe, reverse, d, "live", record=True)
        runs["live"].append(live)
        replay = run(recipe, reverse, d, "tape", tape)[0]
        for x, y in zip(live, replay):
            np.testing.assert_array_equal(x, y)
        del tape
        _, donor = run(recipe, reverse, d+10, "live", record=True)
        runs["mismatch"].append(run(recipe, reverse, d, "tape", donor)[0])
        del donor
        constant = np.broadcast_to(.5, (2*H, len(recipe[0]['idx'])))
        runs['constant'].append(run(recipe, reverse, d, 'tape', constant)[0])
    return dict(seed=seed, initial_fast_port=reverse, exact_replays=2,
                rows={k: score(*pair, reverse) for k, pair in runs.items()})


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=3) as pool:
        data = list(pool.map(trial, [(s, r) for s in range(101, 104) for r in range(2)]))
    OUT.write_text(json.dumps(data, indent=2, allow_nan=False)+"\n", encoding="utf8")
