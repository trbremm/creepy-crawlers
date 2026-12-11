"""Train a three-site reflex volume and test it with its own closed-loop relief."""

import argparse
from datetime import datetime, timezone
from itertools import product
import json
from pathlib import Path
import sys

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F


HERE = Path(__file__).resolve().parent
TICKS, WIDTH, BATCH = 96, 24, 48
TEACHER_STEPS, LOOP_STEPS = 240, 120
KINDS = ("silence", "clear", "blocked", "two", "compact", "spaced")
SEEDS = (11, 29, 47)
TEST = (211, 223, 227)


class LocalReflex(nn.Module):
    """Three shared cells, with sensory endpoints and one motor port."""

    def __init__(self):
        super().__init__()
        self.cell = nn.GRUCell(2 * WIDTH + 4, WIDTH)
        self.register_buffer("neighbors", torch.tensor([[0., 1., 0.], [0.5, 0., 0.5], [0., 1., 0.]]))

    def initial(self, batch):
        return self.neighbors.new_zeros(batch, 3, WIDTH)

    def step(self, signal, state):
        empty = torch.zeros_like(signal[:, 0])
        stimulus = torch.stack((signal[:, 0], empty, empty), dim=1)
        relief = torch.stack((empty, empty, signal[:, 1]), dim=1)
        ports = torch.stack((stimulus, relief), dim=-1)
        messages = self.neighbors @ state
        adjacent = self.neighbors @ ports
        features = torch.cat((state, messages, ports, adjacent), dim=-1)
        state = self.cell(features.flatten(0, 1), state.flatten(0, 1)).reshape_as(state)
        return 6 * state[:, 1, :3], state[:, 0, 3], state


def schedule(rng, kind, delay, strength, sign, blocked_until, start):
    stimulus = np.zeros(TICKS, dtype=np.float64)
    if kind != "silence":
        offsets = {"clear": (0,), "blocked": (0,), "two": (0, 45),
                   "compact": (0, 1, 2, 3), "spaced": (0, 12, 24, 36)}[kind]
        for offset in offsets:
            stimulus[start + offset] = sign * strength
    enable = np.arange(TICKS) >= blocked_until
    return dict(kind=kind, delay=delay, strength=strength, sign=sign, blocked_until=blocked_until,
                start=start, stimulus=stimulus, enable=enable)


def design(seed, training):
    rng = np.random.default_rng(seed)
    if training:
        return [
            schedule(rng, kind, int(rng.choice((1, 3, 6, 9))), float(rng.choice((1, 2, 3, 4, 6, 8, 10))),
                     int(rng.choice((-1, 1))), int(rng.integers(10, 34)) if kind == "blocked" else 0,
                     int(rng.integers(0, 10)))
            for kind in KINDS for _ in range(120)
        ]
    return [
        schedule(rng, kind, delay, strength, sign, age if kind == "blocked" else 0, int(rng.integers(0, 9)))
        for kind, delay, sign, (strength, age) in product(
            KINDS, (1, 3, 4, 6, 8, 9), (-1, 1), ((1.5, 20), (3.5, 40), (8., 10)))
    ]


def inputs(cases):
    return (
        np.stack([case["stimulus"] for case in cases], axis=1),
        np.stack([case["enable"] for case in cases], axis=1),
        np.array([case["delay"] for case in cases]),
    )


class Teacher:
    """Vectorized reference for the training label, with an injectable action history."""

    def __init__(self, size):
        self.charge = np.zeros(size)
        self.armed = np.ones(size, dtype=bool)
        self.pending = np.full(size, -1)

    def observe(self, stimulus, relief, tick):
        self.armed = np.where(relief != 0, False, (stimulus != 0) | self.armed)
        gain = np.where(self.armed, 1.125, 0.5)
        self.charge = np.clip(gain * self.charge + stimulus + 8 * relief, -12, 12)
        self.pending = np.where((relief != 0) | (tick - self.pending >= 6), -1, self.pending)
        action = np.where(self.pending == -1, np.where(abs(self.charge) >= 8, np.sign(self.charge), 0), 0)
        return action.astype(np.int64), self.charge / 12

    def issued(self, action, tick):
        self.pending = np.where(action != 0, tick, self.pending)


def returned(history, delay, tick):
    return -np.where(tick >= delay, history[np.maximum(0, tick - delay), np.arange(len(delay))], 0)


def corpus(cases):
    stimulus, enabled, delay = inputs(cases)
    teacher = Teacher(len(cases))
    actions, feedback, charge, realized = [np.zeros(stimulus.shape) for _ in range(4)]
    for tick in range(TICKS):
        feedback[tick] = returned(realized, delay, tick)
        actions[tick], charge[tick] = teacher.observe(stimulus[tick], feedback[tick], tick)
        realized[tick] = actions[tick] * enabled[tick]
        teacher.issued(actions[tick], tick)
    return actions.astype(np.int64), charge, np.stack((stimulus / 8, feedback), axis=-1), realized


def verify_teacher(cases, actions, charge, realized):
    sys.path.insert(0, str(HERE.parent / "memory"))
    from reflex_beat_probe import Hold, exact_clock, phase_clock
    from reflex_probe import Reflex
    spec = json.loads((HERE / "reflex_graph.json").read_text())
    clock = phase_clock(exact_clock(5, 0), exact_clock(6, 2))
    for k in range(0, len(cases), max(1, len(cases) // 72)):
        case = cases[k]
        source = [float(v).as_integer_ratio() for v in case["stimulus"]]
        from fractions import Fraction
        stimuli = [Fraction(*v) for v in source]
        trace = Reflex(spec, "relief_switch", case["delay"]).run(stimuli, case["enable"], hold=Hold("beat", *clock))
        assert np.array_equal(actions[:, k], [r["action"] / 8 for r in trace]), case
        assert np.array_equal(realized[:, k], [r["realized"] / 8 for r in trace]), case
        assert np.allclose(charge[:, k], [float(Fraction(r["trace"])) / 12 for r in trace]), case


def tensor(data):
    return torch.as_tensor(data, dtype=torch.float32)


def rollout(model, cases, labels=False):
    stimulus, enabled, delay = inputs(cases)
    history = np.zeros(stimulus.shape)
    attempts = np.zeros_like(history)
    state = model.initial(len(cases))
    teacher = Teacher(len(cases)) if labels else None
    scores, states, target_actions, target_charges = [], [], [], []
    for tick in range(TICKS):
        relief = returned(history, delay, tick)
        sensor = tensor(np.stack((stimulus[tick] / 8, relief), axis=-1))
        output, charge, state = model.step(sensor, state)
        attempt = output.detach().argmax(dim=-1).numpy() - 1
        attempts[tick] = attempt
        history[tick] = attempt * enabled[tick]
        if teacher is not None:
            action, expected = teacher.observe(stimulus[tick], relief, tick)
            teacher.issued(attempt, tick)
            scores.append(output)
            states.append(charge)
            target_actions.append(action)
            target_charges.append(expected)
    if teacher is None:
        return attempts, history
    return torch.stack(scores), torch.stack(states), np.stack(target_actions), np.stack(target_charges)


def loss(scores, predicted, actions, target):
    expected = torch.as_tensor(actions + 1, dtype=torch.long)
    choice = F.cross_entropy(scores.flatten(0, 1), expected.flatten(), weight=tensor([4, 1, 4]))
    return choice + 0.35 * F.mse_loss(predicted, tensor(target))


def act_list(sequence):
    return [[t, int(action)] for t, action in enumerate(sequence) if action]


def exam(model, cases, reference):
    with torch.no_grad():
        attempts, actual = rollout(model, cases)
    rows = []
    for case, ref, observed, commands in zip(cases, reference.T, actual.T, attempts.T, strict=True):
        expected, acted = act_list(ref), act_list(observed)
        agreement = [a[1] for a in expected] == [a[1] for a in acted]
        rows.append({
            **{k: v for k, v in case.items() if k not in ("stimulus", "enable")},
            "reference": expected, "realized": acted, "attempts": act_list(commands),
            "agreement": agreement,
            "wrong_sign": sum(a[1] != case["sign"] for a in acted),
            "repeats_over_reference": max(0, len(acted) - len(expected)),
            "timing": [abs(a[0] - b[0]) for a, b in zip(expected, acted)] if agreement else [],
        })
    summary = {}
    for kind in KINDS:
        group = [r for r in rows if r["kind"] == kind]
        timing = [delta for r in group for delta in r["timing"]]
        summary[kind] = dict(total=len(group), matches=sum(r["agreement"] for r in group),
                             quiet=sum(not r["realized"] for r in group),
                             wrong_sign=sum(r["wrong_sign"] for r in group),
                             repeats_over_reference=sum(r["repeats_over_reference"] for r in group),
                             median_timing=float(np.median(timing)) if timing else None)
    matched = [delta for row in rows for delta in row["timing"]]
    median = float(np.median(matched)) if matched else None
    passed = (all(summary[k]["matches"] >= 0.95 * summary[k]["total"] for k in ("clear", "blocked"))
              and summary["silence"]["quiet"] == summary["silence"]["total"]
              and median is not None and median <= 1)
    return {"by_fixture": summary, "median_timing": median, "passed": passed, "rows": rows}


def train(seed):
    torch.manual_seed(seed)
    torch.set_num_threads(1)
    rng = np.random.default_rng(seed)
    training = design(101, True)
    target, charges, observations, _ = corpus(training)
    testing = [case for world in TEST for case in design(world, False)]
    oracle_actions, oracle_charges, _, reference = corpus(testing)
    verify_teacher(testing, oracle_actions, oracle_charges, reference)
    print(f"seed {seed}: checked reference on fresh fixtures; starting training", flush=True)
    model = LocalReflex()
    optimizer = torch.optim.Adam(model.parameters(), lr=0.003)
    progress = []
    for update in range(TEACHER_STEPS + LOOP_STEPS):
        batch = rng.integers(len(training), size=BATCH)
        if update < TEACHER_STEPS:
            state = model.initial(BATCH)
            scores, states = [], []
            for sensor in tensor(observations[:, batch]):
                output, charge, state = model.step(sensor, state)
                scores.append(output)
                states.append(charge)
            result = torch.stack(scores), torch.stack(states), target[:, batch], charges[:, batch]
        else:
            result = rollout(model, [training[i] for i in batch], labels=True)
        objective = loss(*result)
        optimizer.zero_grad()
        objective.backward()
        nn.utils.clip_grad_norm_(model.parameters(), 1)
        optimizer.step()
        if (update + 1) % 60 == 0:
            progress.append([update + 1, round(objective.item(), 5)])
            print(seed, *progress[-1], flush=True)
    result = exam(model, testing, reference)
    result.update(seed=seed, progress=progress, world_seeds=TEST,
                  weights={k: v.tolist() for k, v in model.state_dict().items()})
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    path = HERE / "results" / f"local_reflex_{seed}_{stamp}.json"
    with path.open("x", encoding="utf-8") as file:
        json.dump(result, file, separators=(",", ":"), allow_nan=False)
        file.write("\n")
    print(json.dumps({k: result[k] for k in ("seed", "passed", "median_timing", "by_fixture")}), flush=True)
    print(path, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, choices=SEEDS, required=True)
    train(parser.parse_args().seed)
