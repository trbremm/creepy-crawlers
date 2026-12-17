"""One receiving volume hears the uncued regions. Scoring never feeds back."""
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path

import numpy as np
import torch

from mendel import chorus
from pandora.mozart_access import PAIRS, WORLDS, develop, images, show
from pandora.ring_fixture import strip, warm
from volumes.reminder import Junction
from volumes.self_return import SelfReturn

ARMS = {"delayed":(16, True), "immediate":(1, True), "absent":(0, False),
        "fixed_link":(16, False)}
WAITS = (21, 37, 54)
N = WORLDS*4


def stimuli(patches):
    order = torch.cat((torch.zeros(4, 1, dtype=torch.long), PAIRS), 1).repeat(WORLDS, 1)
    first, second = [show(patches.repeat_interleave(4, 0), order ^ i) for i in (0, 1)]
    a, b = first.clone(), second.clone()
    a[:, 1:] = 0
    b[:, 1:] = 0
    return torch.cat([first, second, a, b, a*0, a.roll(4, 0), b.roll(4, 0), a, b])


def observe(level, state):
    # All comparisons below are scores only. The physical response is level.
    full, other, a, b, blank, u, v, cut_a, cut_b = level.chunk(9)
    distinct = full*other < 0
    def fraction(x):
        return float(x.float().mean())
    def both(x, y):
        return fraction(distinct & (x*full > 0) & (y*other > 0))
    def order(x, y):
        return float((.5+.5*torch.sign((full-other)*(x-y))).mean())
    def nearest(x, y):
        diff = torch.cat([(x-other).abs()-(x-full).abs(), (y-full).abs()-(y-other).abs()])
        return float((.5+.5*diff.sign()).mean())
    p, q, x, y = state.chunk(9)[:4]
    return dict(full=fraction(distinct), both=both(a,b), novel=both(u,v), cut=both(cut_a,cut_b),
                nearest=nearest(a,b), novel_nearest=nearest(u,v), cut_nearest=nearest(cut_a,cut_b),
                any_flip=fraction(torch.cat([a*blank < 0, b*blank < 0])),
                cue_flip=fraction(a*b < 0), order=order(a,b), novel_order=order(u,v),
                state_order=float((.5+.5*torch.sign(((p-q)*(x-y)).sum(1))).mean()),
                mean_shift=float(.5*((a-blank).abs()+(b-blank).abs()).mean()))


def test(parts, seed, trained, receivers, patches, wait):
    rings, starts, board = parts
    frame = stimuli(patches)
    ids = torch.arange(WORLDS*8).reshape(-1, 8)[:, :4].flatten()
    net = Junction(rings, [h[2:3].repeat(len(frame), 1) for h in starts])
    net.links = trained.links[ids].repeat(9,1,1)
    net.mean = trained.mean[ids].repeat(9,1)
    net.links[-2*N:] = 0.
    bank = {}
    for key in (*receivers, "redirect", "opened"):
        original = receivers.get(key, receivers["delayed"])
        r = SelfReturn(board, len(frame), seed, original.lag)
        r.terminal = original.terminal.repeat(9, 1)
        r.gain = original.gain.repeat(9, 1)
        r.offset = original.offset.repeat(9, 1)
        r.rest = original.rest.repeat(9)
        if key == "opened":
            r.gain.zero_()
        bank[key] = r
    # Return the blank twin's history to the cue trials instead of their own.
    redirect = torch.arange(len(frame))
    redirect[2*N:4*N] = torch.arange(4*N, 5*N).repeat(2)
    result = {}
    for t in range(-wait, 48):
        net.step(frame if 0 <= t < 32 else torch.zeros_like(frame))
        hidden = net.read()[:, 16:]
        for name, r in bank.items():
            r.step(hidden, redirect=redirect if name == "redirect" else None)
        if t in (-1, 15, 31, 47):
            result[str(t+1)] = {k:observe(r.level, r.x) for k,r in bank.items()}
    return result


@torch.no_grad()
def trial(job):
    seed, folder, regulate, saved = job
    torch.set_num_threads(1)
    rings = [strip(7, seed+1000*i, 1.) for i in (1, 2, 3)]
    starts = [warm(r, 7) for r in rings]
    board = chorus.grow(chorus.write(points=64, seed=seed, arms=["fixed"], fixed_gains=(.85,)))
    patches = images(seed)
    bank = {k:SelfReturn(board, N, seed, *args, regulate=regulate) for k,args in ARMS.items()}
    if regulate:
        bank["unregulated"] = SelfReturn(board, N, seed)
    if saved is not None:
        trained = develop(rings, starts, patches, seed)
        with np.load(folder/f"return-{seed}.npz") as weights:
            for name, r in bank.items():
                for p in ("terminal", "gain", "offset", "rest"):
                    key = name+"_"+p
                    if key in weights:
                        setattr(r, p, torch.Tensor(weights[key]))
                    elif regulate or p not in ("offset", "rest"):
                        raise KeyError(key)
        data = [test((rings, starts, board), seed, trained, bank, patches, w) for w in WAITS]
        for i, row in enumerate(saved["rows"]):
            for t, arms in row.items():
                for name, scores in arms.items():
                    for key, value in scores.items():
                        if data[i][t][name][key] != value:
                            raise ValueError((seed, i, t, name, key))
        return dict(seed=seed, waits=WAITS, rows=data)
    ids = torch.arange(WORLDS*8).reshape(-1, 8)[:, :4].flatten()
    twin = SelfReturn(board, N, seed, regulate=regulate)
    tick = 0
    def learn(sites):
        nonlocal tick
        hidden = sites[ids, 16:]
        for r in bank.values():
            r.step(hidden, learn=True)
        if tick == 430:
            twin.restore(bank["delayed"].save())
        if tick > 430:
            twin.step(hidden, learn=True)
        tick += 1
    trained = develop(rings, starts, patches, seed, observe=learn)
    for k,v in twin.save().items():
        torch.testing.assert_close(v, bank["delayed"].save()[k], rtol=0, atol=0)
    np.savez_compressed(folder/f"return-{seed}.npz",
                        **{k+"_"+p:getattr(r,p).numpy() for k,r in bank.items()
                           for p in ("terminal", "gain", "offset", "rest")})
    data = [test((rings, starts, board), seed, trained, bank, patches, w) for w in WAITS]
    print(seed, {k:round(np.mean([d["32"][k]["both"] for d in data]), 3)
                 for k in data[0]["32"]}, flush=True)
    return dict(seed=seed, waits=WAITS, restart=True, regulate=regulate, rows=data)


def main(folder, seeds, regulate=False, replay=False):
    folder = Path(folder)
    folder.mkdir(exist_ok=True, parents=True)
    if replay:
        saved = json.loads((folder/"return.json").read_text(encoding="utf8"))
        jobs = [(r["seed"], folder, r.get("regulate", False), r) for r in saved]
    else:
        jobs = [(s, folder, regulate, None) for s in seeds]
    with ProcessPoolExecutor(max_workers=2) as pool:
        rows = list(pool.map(trial, jobs))
    path = folder/("replay.json" if replay else "return.json")
    path.write_text(json.dumps(rows, indent=1, allow_nan=False)+"\n", encoding="utf8")
    for k in rows[0]["rows"][0]["32"]:
        values = [w["32"][k] for row in rows for w in row["rows"]]
        print(k, {p:round(float(np.mean([v[p] for v in values])), 4)
                  for p in ("full","both","nearest","novel_nearest","cut_nearest","order")})
