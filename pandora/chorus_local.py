"""One-way local phase assay, #608. OPENBLAS_NUM_THREADS=1."""
from concurrent.futures import ProcessPoolExecutor
import json

import numpy as np

from pandora.chorus_phase import RESULT, schedules, setup
from volumes.chorus_loops import cut, halves
from volumes.chorus_return import Boundary

OUT = RESULT.with_name("local.json")
WAVE = np.exp(-2j*np.pi*np.arange(16)/16)


def geometry(seed, reverse, mode="oneway"):
    b, ports, load = setup(seed, 0)
    if reverse:
        xyz = b["xyz"].copy()
        xyz[:, 0] = 1 - xyz[:, 0]
        b = dict(b, xyz=xyz)
    b = cut(b, mode, 1., 608)[0]
    a = halves(b)
    ports[1, ~a] = 0
    direct = ~a & (a[b["idx"]] & (b["w"] != 0)).any(1)
    return (b, ports, load), dict(source=a, contact=direct, deeper=~a & ~direct)


def cycles(x):
    return np.abs(x).reshape(-1, 16, x.shape[-1]).transpose(0, 2, 1) @ WAVE / 16


def response(recipe, fast, eps, pulse):
    cell = Boundary(*recipe)
    x = np.empty_like(eps)
    for t in range(137):
        cell.step((fast[t], pulse[t]), eps[t])
        x[t] = cell.x
    prefix = cell.checkpoint()
    out = [cycles(x[57:121]).mean(0)]
    for common in range(3):
        cell.restore(prefix)
        for t in range(137, len(x)):
            value = pulse[t] if t <= 128+16*common else 0.
            cell.step((fast[t], value), eps[t])
            x[t] = cell.x
        out.extend(cycles(x[137:]))
    return np.array(out)


def pairs(recipe, draw, n, single=False):
    b = recipe[0]
    rng = np.random.default_rng([b["card"]["seed"], draw, 1228])
    for _ in range(n):
        pulses = schedules(rng.choice([-4., 4.], 10), single)
        fast = rng.choice([-1., 1.], 201)
        eps = rng.standard_normal((201, len(b["idx"]))) * b["card"]["noise"]
        early, late = [response(recipe, fast, eps, p) for p in pulses]
        yield early - late


def rank(data, axis):
    return (.5 + .5*np.sign((data @ axis.conj()).real).mean(0)).tolist()


def trial(job):
    seed, reverse = job
    recipe, masks = geometry(seed, reverse)
    fit = np.mean([x[0] for x in pairs(recipe, 15, 32)], 0)
    test = np.stack(list(pairs(recipe, 16, 64)))
    single = np.stack(list(pairs(recipe, 16, 64, True)))
    blocked = np.stack(list(pairs(geometry(seed, reverse, "across")[0], 16, 64)))
    a = masks["source"]
    np.testing.assert_array_equal(blocked[:, :, a], test[:, :, a])
    np.testing.assert_array_equal(blocked[:, :, ~a], 0.)
    rows = {}
    for key, mask in masks.items():
        rows[key] = dict(sites=int(mask.sum()), shifted=rank(test[:, :, mask], fit[mask]),
                         single=rank(single[:, :, mask], fit[mask]))
    return dict(seed=seed, reverse=reverse, cut_exact=True, rows=rows)


def report(data):
    for key in data[0]["rows"]:
        for arm in ("shifted", "single"):
            a = np.array([d["rows"][key][arm] for d in data])
            print(key, arm, "drive", a[:, 0].mean(), "wins", sum(a[:, 0] > .5))
            print(a[:, 1:].mean(0).reshape(3, 4).round(4))
            print((a[:, 1:] > .5).sum(0).reshape(3, 4))


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=3) as pool:
        data = list(pool.map(trial, [(s, r) for s in (127, 128, 129) for r in (False, True)]))
    OUT.write_text(json.dumps(data, indent=2, allow_nan=False)+"\n", encoding="utf8")
    report(data)
