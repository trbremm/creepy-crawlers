"""Successive local exceptions open separate contexts. Synthetic transfer school."""

import argparse
import math
import random
from pathlib import Path

import mpmath

from .growth import ENV, Slot, emit, fingerprint, local_server
from .plastic import SEED, Bench, example, question

S = 1.2
Z = float(mpmath.zeta(S))
PERIODS = (11, 17, 23)
THRESHOLD = 0.02


def stream(seed, control="nested"):
    rng = random.Random(seed)
    offsets = [rng.random() * math.tau for _ in PERIODS]
    data = []
    for t in range(768):
        carrier = math.tau * t / 4 + (1.7 if t >= 512 else 0)
        phases = [carrier + math.tau * t / p + o for p, o in zip(PERIODS, offsets)]
        beats = [math.cos(p - carrier) > 0.5 for p in phases]
        # Only the teacher uses this ordering and nesting.
        y = int(beats[0] and not (beats[1] and not beats[2]))
        data.append((t, beats, [math.cos(p) > 0.5 for p in phases], y))
    if control != "nested":
        labels = [r[-1] for r in data] if control == "shuffle" else [0] * len(data)
        rng.shuffle(labels)
        data = [(*row[:-1], y) for row, y in zip(data, labels)]
    return data


def weights(n, mode):
    w = [k ** (-S) / Z for k in range(1, n + 1)]
    if mode == "zeta":
        return w
    kernel = [1 if mode == "uniform" else 0.85**k for k in range(n)]
    scale = sum(w) / sum(kernel)
    return [v * scale for v in kernel]


def grow(train, valid, mode="zeta", channel=1, cap=8, threshold=THRESHOLD):
    # Reuse precisely the same operation at each descendant.
    def spawn(rows, check, available, parent, mask):
        bit = int(2 * sum(r[-1] for r in rows) > len(rows))
        index = len(nodes)
        node = {
            "id": index,
            "parent": parent,
            "gate": mask,
            "column": bit,
            "birth_examples": [r[0] for r in rows],
            "candidates": [],
        }
        nodes.append(node)
        if index >= cap or not available:
            return
        w = weights(len(rows), mode if mode != "cycles" else "zeta")
        mass = sum(w)
        for k in available:
            sub = [r for r in rows if r[channel][k]]
            if len(sub) < 4 or len(sub) == len(rows):
                continue
            option = int(2 * sum(r[-1] for r in sub) > len(sub))
            if option == bit:
                continue

            def signed(r):
                return int(option == r[-1]) - int(bit == r[-1])

            if mode == "cycles":
                ages = [1 + (rows[-1][0] - r[0]) // PERIODS[k] for r in reversed(rows)]
                kernel = [age ** (-S) for age in ages]
                scale = mass / sum(kernel)
                w = [v * scale for v in kernel]
            gain = sum(scale * signed(r) for scale, r in zip(w, reversed(rows)) if r[channel][k])
            transfer = sum(signed(r) for r in check if r[channel][k])
            node["candidates"].append({"gate": k, "gain": gain, "validation": transfer})
        if not node["candidates"]:
            return
        best = max(node["candidates"], key=lambda x: x["gain"])
        if best["gain"] <= threshold or best["validation"] < 2:
            return
        k = best["gate"]
        spawn(
            [r for r in rows if r[channel][k]],
            [r for r in check if r[channel][k]],
            [j for j in available if j != k],
            index,
            k,
        )

    nodes = []
    spawn(train, valid, list(range(len(train[0][channel]))), None, None)
    return nodes


def route(nodes, row, channel=1):
    active = 0
    for node in nodes[1:]:
        if not row[channel][node["gate"]]:
            break
        active = node["id"]
    return active


def examine(seed, mode, channel, control):
    data = stream(seed, control)
    nodes = grow(data[:384], data[384:512], mode, channel)
    exam = data[512:]
    profile = []
    for depth in range(len(nodes)):
        chain = nodes[: depth + 1]
        profile.append(sum(chain[route(chain, r, channel)]["column"] == r[-1] for r in exam))
    return {
        "seed": seed,
        "mode": mode,
        "channel": channel,
        "control": control,
        "gates": [n["gate"] for n in nodes[1:]],
        "correct": profile,
        "n": len(exam),
    }


def compile_contexts(nodes, data):
    # Populate every context from its own routed experience. No exam labels.
    contexts = []
    for node in nodes:
        ids = [t for t in node["birth_examples"] if route(nodes, data[t]) == node["id"]][-4:]
        rng = random.Random(479)
        examples = []
        for t in ids:
            x, y = rng.sample(range(1, 10), 2)
            examples.append((t, "field", "moss", x, y, data[t][-1]))
        contexts.append(
            {
                "id": node["id"],
                "examples": examples,
                "prompt": SEED + "".join(map(example, examples)),
            }
        )
    return contexts


def run(out, live=False, mode="zeta", seed=11):
    out.mkdir(parents=True, exist_ok=False)
    results = [
        examine(seed, mode, channel, control)
        for seed in (11, 29, 47, 53, 67, 83)
        for mode, channel, control in [
            ("zeta", 1, "nested"),
            ("uniform", 1, "nested"),
            ("exp", 1, "nested"),
            ("zeta", 2, "nested"),
            ("zeta", 1, "shuffle"),
            ("zeta", 1, "constant"),
        ]
    ]
    followup = [
        examine(i, m, 1, "nested")
        for i in (101, 103, 107, 109, 113, 127)
        for m in ("cycles", "uniform", "zeta", "exp")
    ]
    data = stream(seed)
    nodes = grow(data[:384], data[384:512], mode)
    contexts = compile_contexts(nodes, data)
    emit(
        out / "tree.json",
        {
            "zeta": Z,
            "s": S,
            "nodes": nodes,
            "contexts": contexts,
            "results": results,
            "followup": followup,
            "mode": mode,
            "seed": seed,
        },
    )
    print(seed, mode, len(nodes), "contexts", flush=True)
    if not live:
        return
    bench = Bench(out)
    replies = []
    with local_server(out, slot_dir=out) as server:
        bench.slot = Slot(*server)
        for context in contexts:
            prompt = context["prompt"]
            bench.ask(prompt, "prime")
            saved = bench.slot.snapshot("save", f"context-{context['id']}.bin")
            # All contexts get the same questions. Only the inherited history varies.
            for x, y in [(2, 9), (9, 2), (4, 7), (7, 4)]:
                query = question(("", "field", "moss", x, y, None))
                digit = bench.ask(prompt + query, "probe")
                replies.append(
                    dict(
                        context=context["id"],
                        saved=saved["n_saved"],
                        x=x,
                        y=y,
                        prediction=digit,
                        call=bench.n,
                    )
                )
            print(context["id"], [r["prediction"] for r in replies[-4:]], flush=True)
    scores = {}
    for label in ("root", "routed", "rotated"):
        hits = 0
        for row in data[512:]:
            i = route(nodes, row)
            if label == "root":
                i = 0
            if label == "rotated":
                i = (i + 1) % len(contexts)
            for r in replies[4 * i : 4 * i + 4]:
                hits += int(r["prediction"] == str(r["y" if row[-1] else "x"]))
        scores[label] = hits
    emit(
        out / "readout.json",
        dict(
            model=fingerprint(ENV / "models/qwen.gguf"),
            replies=replies,
            replay_scores=scores,
            replayed=1024,
        ),
    )
    print(scores)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--live", action="store_true")
    p.add_argument("--mode", choices=("zeta", "cycles", "uniform", "exp"), default="zeta")
    p.add_argument("--seed", type=int, default=11)
    args = p.parse_args()
    run(args.out, args.live, args.mode, args.seed)
