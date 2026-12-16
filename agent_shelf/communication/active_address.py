"""Choose one verification request before dispatching fresh reads."""

import argparse
import json
import shutil
from itertools import product
from pathlib import Path

import torch

from .address_bud import GENE, SEEDS, Bud, tokens
from .blind import (
    ENV,
    Bench,
    Slot,
    compile_contexts,
    emit,
    fingerprint,
    grow,
    local_server,
    question,
    stream,
    test_memories,
)

OFFERS = [(5, 5), (2, 4), (7, 7), (5, 6)]
FRESH = [(9, 6), (6, 9), (1, 3), (3, 1)]


def load_models(folder):
    torch.set_num_threads(1)
    models = []
    for seed in SEEDS:
        model = Bud(GENE)
        model.load_state_dict(torch.load(folder / f"bud-{seed}.pt", weights_only=True))
        models.append(model.eval().requires_grad_(False))
    return models


def distribution(models, values, target, reverse):
    inputs = torch.tensor([tokens(values, target, reverse)])
    return torch.stack([model(inputs)[0, -1, :3].softmax(0) for model in models]).mean(0).tolist()


def propose(models, options, reverse):
    return [
        min(distribution(models, v, v[k], reverse)[j] for j, k in enumerate("AB")) for v in options
    ]


def decide(models, values, target, reverse):
    probs = distribution(models, values, str(target), reverse)
    return "AB?"[max(range(3), key=probs.__getitem__)]


def plan(models, reads):
    routes = []
    for swap, reverse in product(range(2), repeat=2):
        options = [{"A": a, "B": b} for a, b in zip(reads[swap], reads[1 - swap])]
        scores = propose(models, options, reverse)
        chosen = max(range(len(scores)), key=scores.__getitem__)
        for goal in (0, 1):
            # Teacher supplies just the answer to the chosen question.
            verified = OFFERS[chosen][goal]
            name = decide(models, options[chosen], verified, reverse)
            control = decide(models, options[0], OFFERS[0][goal], reverse)
            physical = None if name == "?" else swap ^ int(name == "B")
            routes.append(
                dict(
                    swap=swap,
                    reverse=reverse,
                    goal=goal,
                    scores=scores,
                    chosen=chosen,
                    verified=verified,
                    name=name,
                    physical=physical,
                    first=control,
                )
            )
    return routes


def run(memory, school, out):
    out.mkdir(parents=True, exist_ok=False)
    state = json.loads((memory / "training.json").read_text())
    if state["model"] != fingerprint(ENV / "models/qwen.gguf"):
        raise ValueError("Wrong model")
    for snap in state["snapshots"]:
        name = snap["filename"]
        if Path(name).name != name or fingerprint(memory / name) != snap["digest"]:
            raise ValueError("Wrong snapshot")
        shutil.copyfile(memory / name, out / name)
    data = stream(11)
    prompts = [
        c["prompt"] for c in compile_contexts(grow(data[:384], data[384:512], "uniform"), data)[:2]
    ]
    models = load_models(school)
    bench = Bench(out)
    with local_server(out, slot_dir=out) as server:
        bench.slot = Slot(*server)
        reads = test_memories(bench, prompts, OFFERS, state["snapshots"])
        routes = plan(models, reads)
        emit(out / "plan.json", dict(reads=reads, routes=routes))
        print(reads, [(r["chosen"], r["physical"], r["goal"]) for r in routes], flush=True)
    frozen = fingerprint(out / "plan.json")
    results = []
    with local_server(out, slot_dir=out) as server:
        bench.slot = Slot(*server)
        for route in json.loads((out / "plan.json").read_text())["routes"]:
            i = route["physical"]
            if i is None:
                results.append([])
                continue
            snap = state["snapshots"][i]
            restored = bench.slot.snapshot("restore", snap["filename"])
            if restored["n_restored"] != snap["tokens"]:
                raise ValueError("Incomplete checkpoint")
            results.append(
                [
                    bench.ask(prompts[i] + question(("", "field", "moss", x, y, None)), "probe")
                    for x, y in FRESH
                ]
            )
    correct = sum(
        reply == str(pair[r["goal"]])
        for r, answers in zip(routes, results)
        for reply, pair in zip(answers, FRESH)
    )
    emit(
        out / "result.json",
        dict(frozen=frozen, replies=results, correct=correct, total=len(routes) * len(FRESH)),
    )
    print(correct, len(routes) * len(FRESH))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("memory", type=Path)
    p.add_argument("school", type=Path)
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args()
    run(args.memory, args.school, args.out)
