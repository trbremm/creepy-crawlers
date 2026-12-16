"""Replay a public-word diagnosis on the frozen blind assembly. No training."""
import os
for var in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ[var] = "1"

import itertools
import json
from pathlib import Path
import sys

import numpy as np
import torch

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "sandbox/experiments/blind_assembly"
sys.path.insert(0, str(SOURCE))
import grow as g

torch.set_num_interop_threads(1)
SEEDS = (11, 29, 47)
GRID = np.array(list(itertools.product(range(8), *[range(4)] * 3)))
MENU = {"intact": (0, 0), "inner": (1, 0), "outer": (0, 1), "both": (1, 1)}


def subject(seed):
    """Only the experimenter can set shifts or inspect dictionaries."""
    base = SOURCE / "frozen" / str(seed)
    rules = dict(zip("EF", json.loads(base.with_suffix(".json").read_text())["rounds"]))
    models = {}
    for key, state in torch.load(base.with_suffix(".pt"), weights_only=True, map_location="cpu").items():
        bud = g.Bud(g.GENOME)
        bud.load_state_dict(state)
        models[key] = bud.eval().requires_grad_(False)

    @torch.inference_mode()
    def ask(rows, shifts, compensate=False):
        def emit(key, x, ops):
            if key in models:
                tokens = torch.stack((g.names[x], g.verbs[ops[:, 0]]), 1)
                ids = models[key](tokens)[:, -1].argmax(-1)
                return np.array([g.NAMES.index(g.VOCAB[t]) for t in ids.tolist()])
            a, b, u, v = rules[key]["plan"]
            raw = emit(a, x, ops[:, np.array(u) - 1])
            delta = shifts["EF".index(key)]
            d = np.array(rules[key]["dictionary"])
            if compensate:
                d = np.roll(d, delta)
            return emit(b, d[(raw + delta) % 8], ops[:, np.array(v) - 1])

        return [g.NAMES[t] for t in emit("F", rows[:, 0], rows[:, 1:])]
    return ask


def signatures(calibration, probes):
    """A public transcript points to a set of possible fault labels."""
    result = {}
    for (_, label), words in calibration.items():
        key = " ".join(words[q] for q in probes)
        result.setdefault(key, set()).add(label)
    return {k: sorted(v) for k, v in result.items()}


def schedule(calibration, known):
    tables = [calibration]
    if known:
        tables = [{k: v for k, v in calibration.items() if k[0] == s} for s in SEEDS]

    def separates(probes):
        return all(all(len(labels) == 1 for labels in signatures(t, probes).values())
                   for t in tables)

    singles = [q for q in range(len(GRID)) if separates((q,))]
    if singles:
        return len(singles), [singles[0]]
    return 0, list(next(pair for pair in itertools.combinations(range(len(GRID)), 2)
                        if separates(pair)))


def question(q):
    x, *ops = GRID[q]
    return " ".join([g.NAMES[x]] + [g.COLORS[v] for v in ops])


def run():
    subjects = {s: subject(s) for s in SEEDS}
    calibration = {(s, label): ask(GRID, shift)
                   for s, ask in subjects.items() for label, shift in MENU.items()}
    # Negative control before any search. Same/different discards the identity of wrong words.
    correct = {k: [a == b for a, b in zip(words, calibration[k[0], "intact"])]
               for k, words in calibration.items()}
    assert all(not any(correct[s, label]) for s in SEEDS for label in ("inner", "outer"))
    result = {"matches_intact": {s: {k: sum(correct[s, k]) for k in MENU} for s in SEEDS}}
    for s, ask in subjects.items():
        for shift in list(MENU.values())[1:]:
            assert ask(GRID, shift, True) == calibration[s, "intact"]
    result["restored_matches_per_seed_per_shift"] = len(GRID)
    for known in (True, False):
        count, probes = schedule(calibration, known)
        tests = {}
        for s, ask in subjects.items():
            lookup = signatures({k: v for k, v in calibration.items()
                                 if not known or k[0] == s}, probes)
            tests[s] = {}
            for label, shift in {**MENU, "restored": (1, 1),
                                 "inner+2": (2, 0), "outer+2": (0, 2)}.items():
                words = " ".join(ask(GRID[probes], shift, label == "restored"))
                decision = lookup.get(words, ["unknown"])
                if label in MENU or label == "restored":
                    assert decision == ["intact" if label == "restored" else label]
                tests[s][label] = [words, *decision]
        result["known_seed" if known else "hidden_seed"] = dict(
            separating_singles=count, indices=probes, prompts=list(map(question, probes)),
            tests=tests, first_prompt_signatures=signatures(calibration, [0]))
    return result


if __name__ == "__main__":
    path = HERE / "evidence.json"
    output = json.dumps(run(), indent=2) + "\n"
    if path.exists():
        assert path.read_text() == output
        print("Exact replay:", path)
    else:
        path.write_text(output)
        print(output)
