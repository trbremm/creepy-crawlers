"""Generate paired creature trials for creature_prune.js, one creature per process."""
import argparse
from copy import copy
from itertools import combinations, product
import json
import math
import numpy as np
import torch
import rigs as R

TICKS = 32
SUMS = (-0.25, 0.0, 0.25)
SPLITS = tuple(product((-0.1875, 0.0, 0.1875), repeat=2))
SETUPS = {
    'fly': (('flight', ('climb-y', 'turn-y'), (500, 503), 4.0),),
    'biped': (('fixed-speed', ('mark',), (900, 903), 4.0),
              ('walk-to-mark', ('mark',), (900, 903), 4.0)),
    'bug': (('seeing', ('mirrored-eye',), (100000, 100003), 12.0),),
}


class FirstEye:
    def __init__(self, eye):
        self.eye = eye

    def step(self, *args):
        self.out = self.eye.step(*args)
        return self.out


class CopyReflection:
    def __init__(self, first, mirror_index):
        self.first = first
        self.mirror_index = mirror_index

    def step(self, _):
        # Seer will undo this reflection, so averaging uses the first eye twice.
        return self.first.out[:, self.mirror_index, :]


def cut_mirror(seer):
    seer.eye = FirstEye(seer.eye)
    seer.eyem = CopyReflection(seer.eye, seer.mi)


def cut_mark(rig):
    # The mark volume is the last independent block in PartAdders. Keep the
    # five-slot board interface, but update state only for the first four.
    bank = copy(rig.A)
    bank.st = bank.st[:-1]
    bank.n = len(bank.st)
    size = sum(strip.N for strip in bank.st)
    bank.W = bank.W[:size, :size].contiguous()
    bank.fw = bank.fw[:size, :2 * bank.n, :].contiguous()
    bank.rd = bank.rd[:bank.n, :size, :].contiguous()
    bank.h = bank.h[:, :size].contiguous()
    for field in ('base', 'A', 'isf'):
        setattr(bank, field, getattr(bank, field)[:size].contiguous())

    def compact_step(a, b):
        output = np.zeros_like(a)
        output[:-1] = bank.step(a[:-1], b[:-1])
        return output

    rig.A.step = compact_step


def configure(rig, creature, cuts):
    if not cuts:
        return
    if creature == 'bug':
        cut_mirror(rig.seer)
        return
    if creature == 'biped':
        cut_mark(rig)
        return
    bank = rig.brain.A
    step = bank.step
    cuts_at = {'climb-y': (3, 1), 'turn-y': (4, 1)}

    def masked(a, b):
        result = step(a, b).copy()
        for cut in cuts:
            result[cuts_at[cut]] = 0
        return result

    bank.step = masked


def make(creature, mode, seed, world, seconds):
    if creature == 'fly':
        return R.FlyRig(seed, world_seed=world, secs=seconds)
    if creature == 'biped':
        return R.BipedRig(seed, world_seed=world, target=1.0 if mode == 'walk-to-mark' else None, secs=seconds)
    return R.BugRig(sd=seed, world_seed=world, secs=seconds)


def body_state(rig, creature):
    if creature == 'fly':
        f = rig.fly
        return np.concatenate([f.p, f.v, f.Rm.ravel(), f.w])
    if creature == 'biped':
        return np.concatenate([rig.w.d.qpos, rig.w.d.qvel])
    e = rig.e
    return np.concatenate([rig.head, [e.th], e.a, np.asarray(rig.act).ravel()])


def episode(rig, creature):
    trace = []
    while not rig.done():
        rig.step()
        trace.append(body_state(rig, creature))
    if creature == 'fly':
        score = dict(eaten=rig.eaten, crashes=rig.crashes)
    elif creature == 'biped':
        position = rig.w.senses()['comx']
        score = dict(fell=rig.fell, walked_m=position - rig.x0,
                     mark_error_m=None if rig.target is None else abs(position - rig.target))
    else:
        score = dict(eaten=rig.eaten)
    return np.array(trace), score


@torch.no_grad()
def adder_probe(rig, creature, mode, sweep=False):
    targets = np.linspace(-0.25, 0.25, 5) if sweep else SUMS
    if mode == 'fixed-speed':
        targets = (0.0,)
    pairs = list(product(targets, SPLITS))
    target = np.array([[t, 0.0] for t, _ in pairs])
    split = np.array([s for _, s in pairs])
    fields = torch.tensor(np.stack([target / 2 + split, target / 2 - split], axis=1), dtype=torch.float32)
    if creature == 'fly':
        strips = dict(climb=rig.brain.A.inner.st[3], turn=rig.brain.A.inner.st[4])
    else:
        strips = dict(mark=rig.A.st[4])
    readouts = {}
    for name, strip in strips.items():
        h = strip.zeros(len(pairs))
        for _ in range(TICKS):
            h, arrows = strip.step(h, fields)
        readouts[name] = arrows[:, 1].tolist()
    return dict(targets=target.tolist(), ports=readouts)


def bug_probe(rig, seed, cuts, sweep=False):
    targets = []
    eye = []
    steer = []
    bearings = np.linspace(-math.pi / 3, math.pi / 3, 5) if sweep else (-math.pi / 3, 0.0, math.pi / 3)
    for bearing, distance in product(bearings, (2.0, 6.0, 10.0)):
        seer = rig.SB.Seer(seed, seed, 12)
        if cuts:
            cut_mirror(seer)
        food = distance * np.array([[math.cos(bearing), math.sin(bearing)]])
        sensor = rig.SB.ring_eyes(np.zeros(2), 0.0, food, seer.N)
        for _ in range(TICKS):
            value = seer.step(sensor)
        targets.append([bearing])
        eye.append(seer.m[0].tolist())
        steer.append([value])
    return dict(targets=targets, ports=dict(eye=eye, steer=steer))


def response_trials(creature, seeds):
    rows = []
    for mode, candidates, worlds, seconds in SETUPS[creature]:
        if mode == 'fixed-speed':
            continue
        for seed, (fold, world) in product(seeds, zip(('compile', 'validation'), worlds)):
            rig = make(creature, mode, seed, world, seconds)
            probe = (bug_probe(rig, seed, (), sweep=True) if creature == 'bug'
                     else adder_probe(rig, creature, mode, sweep=True))
            rows.append(dict(mode=mode, seed=seed, fold=fold, cuts=(), probe=probe))
            if creature == 'bug':
                probe = bug_probe(rig, seed, candidates, sweep=True)
                rows.append(dict(mode=mode, seed=seed, fold=fold, cuts=candidates, probe=probe))
    return dict(creature=creature, probe_ticks=TICKS, rows=rows)


def run(creature, seeds):
    rows = []
    for mode, candidates, worlds, seconds in SETUPS[creature]:
        for seed, (fold, world) in product(seeds, zip(('compile', 'validation'), worlds)):
            baseline_trace = baseline_score = None
            for count in range(len(candidates) + 1):
                for cuts in combinations(candidates, count):
                    rig = make(creature, mode, seed, world, seconds)
                    if not cuts or creature == 'bug':
                        probe = bug_probe(rig, seed, cuts) if creature == 'bug' else adder_probe(rig, creature, mode)
                    else:
                        probe = None
                    configure(rig, creature, cuts)
                    trace, score = episode(rig, creature)
                    if not cuts:
                        baseline_trace, baseline_score = trace, score
                    overlap = min(len(trace), len(baseline_trace))
                    error = float(np.max(np.abs(trace[:overlap] - baseline_trace[:overlap])))
                    matches = (len(trace) == len(baseline_trace) and error <= 1e-8
                               and score == baseline_score)
                    rows.append(dict(mode=mode, seed=seed, fold=fold, world=world, seconds=seconds,
                                     cuts=cuts, ticks=len(trace), body_max_delta=error,
                                     behavior_matches=matches, score=score, probe=probe))
            print(f'{creature} {mode} seed {seed} world {world} done', flush=True)
    return dict(creature=creature, probe_ticks=TICKS, rows=rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('creature', choices=SETUPS)
    parser.add_argument('output')
    parser.add_argument('--seed', type=int, choices=(1, 2, 3), help='run one seed to split the workload')
    parser.add_argument('--response-only', action='store_true', help='measure unquantized task-port curves')
    args = parser.parse_args()
    experiment = response_trials if args.response_only else run
    data = experiment(args.creature, (args.seed,) if args.seed else (1, 2, 3))
    with open(args.output, 'x', encoding='utf-8') as file:
        json.dump(data, file, allow_nan=False, separators=(',', ':'))
