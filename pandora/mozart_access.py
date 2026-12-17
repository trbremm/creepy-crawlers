"""Paired indexing assay. Only the environment and scorer know which images co-occur."""
from itertools import product
import json
from pathlib import Path
import numpy as np
import torch

from mozart import phasors
from pandora.ring_fixture import strip, warm
from volumes.reminder import Junction

WORLDS = 16
PAIRS = torch.tensor(list(product(range(2), repeat=2)))


def images(seed, n=WORLDS):
    rng = np.random.default_rng([seed, 1500])
    # Two independent equal-energy, balanced contrast patches per region.
    return torch.Tensor(np.where(rng.random((n, 3, 2, 16)).argsort(-1) < 8, 1., -1.))


def show(patches, indices):
    return patches[torch.arange(len(patches))[:, None], torch.arange(3), indices]


def develop(rings, starts, patches, seed, observe=None):
    n = len(patches)
    net = Junction(rings, [s[:1].repeat(n*8, 1) for s in starts])
    rng = np.random.default_rng([seed, 1501])
    order = rng.permutation([0, 1]*12)
    mixed = np.stack([order, rng.permutation(order), rng.permutation(order)], 1)
    assignment = torch.cat((torch.zeros(4, 1, dtype=torch.long), PAIRS), 1)
    for t, item in enumerate(order):
        idx = torch.cat((assignment ^ int(item), assignment ^ torch.tensor(mixed[t])))
        frame = show(patches.repeat_interleave(8, 0), idx.repeat(n, 1))
        for _ in range(24):
            net.step(frame, True)
            if observe is not None:
                observe(net.read())
        for _ in range(12):
            net.step(torch.zeros_like(frame), True)
            if observe is not None:
                observe(net.read())
        if t == 11:
            twin = Junction(rings, net.h)
            twin.restore(net.save())
            twin.step(frame, True)
            state = net.save()
            net.step(frame, True)
            for x, y in zip(net.save(), twin.save()):
                assert torch.equal(x, y)
            net.restore(state)
    return net


def access(rings, starts, light, learned=None, baseline=False):
    n = len(light)
    net = Junction(rings, [h[2:3].repeat(n, 1) for h in starts])
    if learned is not None:
        net.mean, net.links = learned
    def observe(frame):
        states, signals, currents = [], [], []
        for t in range(32):
            signals.append(net.step(frame))
            currents.append(net.contact.reshape(n, 3, 16))
            states.append(net.read().reshape(n, 3, 16))
        x = torch.stack(states[-16:]).mean(0).numpy()
        z = phasors(torch.stack(signals, 2).numpy(), 1/16, blocks=1)[..., 0]
        return x, z, torch.stack(currents[-16:]).mean(0).numpy()
    if baseline:
        before = observe(torch.zeros_like(light))
        return before, observe(light), observe(torch.zeros_like(light))
    return observe(light), observe(torch.zeros_like(light))


def phase_views(z):
    a, b, c = np.moveaxis(z, -1, 0)
    return dict(A=a, B=b, C=c, AB=a*b.conj(), AC=a*c.conj(), BC=b*c.conj(),
                ABC=a*b.conj()**2*c)


def score(obs, refs, target):
    # References include all four possible completions of the given A.
    x, z, current = obs
    rx, rz, _ = refs
    chosen = []
    for i in [1, 2]:
        dist = ((x[:, None, i]-rx[:, :, i])**2).sum(-1)
        chosen.append(PAIRS.numpy()[dist.argmin(1), i-1])
    pred = np.stack(chosen, 1)
    correct = pred == target
    rows = dict(B=float(correct[:, 0].mean()), C=float(correct[:, 1].mean()),
                joint=float(correct.all(1).mean()))
    # Compare opposite reminders at exactly the same learned contacts.
    # Templates come from physically stimulating the missing sites.
    ref = rx[np.arange(len(target)), 2*target[:, 0]+target[:, 1]]
    def difference(v):
        a = v.reshape(-1, 2, 4, 3, 16)
        return a[:, 0, :, 1:] - a[:, 1, :, 1:]
    for key, values in (("current", current), ("state", x)):
        dot = (difference(ref)*difference(values)).sum(-1)
        vote = .5+.5*np.sign(dot)
        rows["paired_"+key] = float(vote.prod(-1).mean())
    # Rows are ordered by world, A cue, B assignment, C assignment.
    p = pred.reshape(-1, 2, 2, 2)
    for i, key in enumerate(("B", "C")):
        flipped = np.flip(p, axis=i+1)
        rows["swap_"+key] = float(((flipped[..., i]!=p[..., i]) &
                                   (flipped[..., 1-i]==p[..., 1-i])).mean())
    templates = phase_views(rz)
    for name, value in phase_views(z).items():
        dist = abs(value[:, None] - templates[name])
        ties = dist <= dist.min(1, keepdims=True)+1e-9
        answer = 2*target[:, 0]+target[:, 1]
        rows["phase_"+name] = float((ties[np.arange(len(target)), answer]/ties.sum(1)).mean())
    return rows


def one_cue(value, prior, reference, target, details=None):
    """Compare with each hidden patch's alternative, never a second test cue."""
    answer = 2*target[:, 0]+target[:, 1]
    d = value-prior
    votes = []
    for i, bit in ((1, 2), (2, 1)):
        def template(index):
            return reference[np.arange(len(answer)), index, i]
        direction = template(answer)-template(answer ^ bit)
        votes.append(.5+.5*np.sign((d[:, i]*direction).sum(-1)))
    if details is not None:
        # Both endpoints of the intervention must identify BOTH patches.
        # Axes within a world are reminder, B assignment and C assignment.
        solved = ((votes[0] == 1) & (votes[1] == 1)).reshape(-1, 2, 2, 2)
        for i, label in enumerate(("cue", "B", "C"), 1):
            details[label] = float((solved & np.flip(solved, axis=i)).mean())
    return float((votes[0]*votes[1]).mean())


@torch.no_grad()
def trial(seed, baseline=False):
    torch.set_num_threads(1)
    rings = [strip(7, seed+1000*i, 1.) for i in (1, 2, 3)]
    starts = [warm(r, 7) for r in rings]
    patches = images(seed)
    trained = develop(rings, starts, patches, seed)
    cue = torch.arange(2).repeat_interleave(4).repeat(WORLDS)
    target = PAIRS.repeat(2*WORLDS, 1) ^ cue[:, None]
    idx = torch.cat((cue[:, None], PAIRS.repeat(2*WORLDS, 1)), 1)
    full = show(patches.repeat_interleave(8, 0), idx)
    partial = full.clone()
    partial[:, 1:] = 0
    template = access(rings, starts, full, baseline=baseline)[-2:]
    refs = [tuple(v.reshape(-1, 4, *v.shape[1:]).repeat(4, axis=0) for v in group)
            for group in template]
    ids = torch.arange(WORLDS).repeat_interleave(8)*8 + torch.arange(4).repeat(WORLDS*2)
    rows = {}
    novel = partial.reshape(WORLDS, 8, 3, 16).roll(1, 0).reshape_as(partial)
    for mode in ("cue", "blank", "cut", "mixed", "novel"):
        k = ids+4 if mode == "mixed" else ids
        learned = None if mode == "cut" else (trained.mean[k], trained.links[k])
        stimulus = {"blank":partial*0, "novel":novel}.get(mode, partial)
        run = access(rings, starts, stimulus, learned, baseline)
        result = run[-2:]
        rows[mode] = {name:score(obs, ref, target.numpy())
                      for name, obs, ref in zip(("during", "after"), result, refs)}
        if baseline:
            blank = access(rings, starts, partial*0, learned, True)
            rows[mode]["switches"] = {}
            for name, obs, silent in zip(("during", "after"), result, blank[-2:]):
                for key, base in (("prior", run[0]), ("counterfactual", silent)):
                    rows[mode][key+"_"+name] = one_cue(
                        obs[0], base[0], refs[0][0], target.numpy(),
                        rows[mode]["switches"] if (name, key) == ("during", "prior") else None)
    print(seed, [(k, round(v["during"]["joint"], 3), round(v["after"]["joint"], 3),
                  round(v["after"]["phase_ABC"], 3)) for k,v in rows.items()], flush=True)
    return dict(seed=seed, rows=rows)


def main(folder, seeds, baseline=False):
    from concurrent.futures import ProcessPoolExecutor
    folder = Path(folder)
    folder.mkdir(exist_ok=True, parents=True)
    with ProcessPoolExecutor(max_workers=2) as pool:
        rows = list(pool.map(trial, seeds, [baseline]*len(seeds)))
    (folder/"access.json").write_text(json.dumps(rows, indent=1, allow_nan=False)+"\n", encoding="utf8")
