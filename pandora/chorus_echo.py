"""Paired training and omitted beats for #608. OPENBLAS_NUM_THREADS=1."""
from concurrent.futures import ProcessPoolExecutor
import json

import numpy as np

from volumes.chorus_slow import signals
from pandora.chorus_irregular import (
    H, OUT, evolve, inputs, irregular, measure, noise, setup, targets, train,
)

RESULT = OUT.with_name("echo.json")
BURSTS = 128
WIDTH = 256
LAST = 176


def trains(seed, bursts=BURSTS):
    """Same signs and endpoints. Displace only the ten interior events."""
    rng = np.random.default_rng([seed, 608, 10])
    regular = np.zeros((bursts, WIDTH))
    jitter = np.zeros_like(regular)
    times = np.arange(0, LAST+1, 16)
    signs = rng.choice([-4., 4.], (bursts, len(times)))
    regular[:, times] = signs
    offsets = rng.integers(-6, 7, signs.shape)
    offsets[:, [0, -1]] = 0
    jitter[np.arange(bursts)[:, None], times + offsets] = signs
    return regular.ravel(), jitter.ravel()


def contrast(output):
    """Absolute response versus nearby ticks, aligned to a 16-tick reader."""
    center = LAST + np.array([16, 32, 48])
    a = np.abs(output.reshape(-1, WIDTH))
    return (a[:, center] - (a[:, center-4] + a[:, center+4])/2).mean(0)


def omissions(recipe, port, readers, n=BURSTS*WIDTH):
    b = recipe[0]
    sig = signals(b, 10, n, (1, 16))
    eps = noise(b, 10, n)
    states = []
    for pulse in trains(b["card"]["seed"], n//WIDTH):
        sig[1] = pulse
        states.append(evolve(recipe, port, None, sig, eps, "live")[0])
    diff = (states[0] - states[1]).reshape(-1, WIDTH, states[0].shape[1])
    rms = np.sqrt(np.mean(diff[:, LAST + np.array([0, 16, 32, 48])]**2, axis=(0, 2)))
    echo = {}
    for name, beta in readers.items():
        echo[name] = [contrast(x @ beta[:-1, -2] + beta[-1, -2]).tolist() for x in states]
    return rms.tolist(), echo


def trial(ref):
    seed, port = ref["seed"], ref["fast_port"]
    recipe = setup(seed, port)
    original, pooled, _ = train(recipe, port)
    _, matched, _ = train(recipe, port, (16, 16, 16))
    readers = dict(original=original, matched=matched, pooled=pooled)
    sig = inputs(recipe[0], 9)[0]
    sig[1, H:] = irregular(seed, H)
    eps = noise(recipe[0], 9, 2*H)
    x = evolve(recipe, port, None, sig, eps, "live")[0][H:]
    y = targets(sig)[H:]
    rows = {name: measure(x, beta, y) for name, beta in readers.items()}
    for name in ("original", "pooled"):
        for key, value in rows[name].items():
            np.testing.assert_allclose(value, ref["rows"][name][key], atol=1e-10, rtol=0)
    rms, echo = omissions(recipe, port, readers)
    return dict(seed=seed, fast_port=port, rows=rows, state_rms=rms, echo=echo)


def report(data):
    print("RMS at 0,16,32,48", np.mean([d["state_rms"] for d in data], 0))
    for name in data[0]["rows"]:
        rows = [d["rows"][name] for d in data]
        print(name, np.mean([[r[k] for k in ("pulse16", "pulse32", "fast")] for r in rows], 0),
              np.sum([r["correct"] for r in rows], 0)/np.sum([r["events"] for r in rows], 0))
        c = np.array([d["echo"][name] for d in data])
        delta = c[:, 0] - c[:, 1]
        print("regular, jitter", c.mean(0), "excess", delta.mean(0), "wins", (delta > 0).sum(0))
    for a, b in [("matched", "original"), ("pooled", "matched")]:
        diff = np.array([d["rows"][a]["pulse16"] - d["rows"][b]["pulse16"] for d in data])
        print(a, "-", b, diff, diff.mean())


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=3) as pool:
        data = list(pool.map(trial, json.loads(OUT.read_text(encoding="utf8"))))
    RESULT.write_text(json.dumps(data, indent=2, allow_nan=False)+"\n", encoding="utf8")
    report(data)
