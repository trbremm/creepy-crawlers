"""Frozen comparisons, feedback and bounded search."""

import json
import random
import re
from collections import Counter, defaultdict
from functools import lru_cache

from .cases import generate
from .protocol import BASE, BOARD, GENES

SEEDS = (53, 67, 83)


def marks(row):
    return [int(row["answers"][i : i + 1] == [value]) for i, value in enumerate(row["expected"])]


def score(rows):
    scores = list(zip(*map(marks, rows)))
    cost = sum(r["tokens"] for r in rows)
    right = sum(map(sum, scores))

    def contains(row):
        # A surface check only. Digits alone do not prove correct binding.
        digits = set(re.findall(r"\b\d+\b", str(row["packet"])))
        return all(str(v) in digits for v in row["case"]["values"] if v is not None)

    return {
        "n": len(rows),
        "correct": right,
        "accuracy": right / (4 * len(rows)),
        "all_numbers_visible": sum(map(contains, rows)),
        "recoveries": sum(bool(r.get("request")) for r in rows),
        "recovery_net": sum(
            sum(marks(r)) - sum(marks(dict(r, answers=r["initial"])))
            for r in rows
            if r.get("request")
        ),
        "by_question": list(map(sum, scores)),
        "tokens": cost,
        "both_values": sum(s[0] * s[2] for s in map(marks, rows)),
        "calls": sum(len(r["calls"]) for r in rows),
        "per_cost": right / max(1, cost),
    }


def summary(rows):
    groups = defaultdict(list)
    for row in rows:
        c = row["case"]
        for family in ("all", c["family"]):
            groups["/".join((c["split"], family, row["mode"]))].append(row)
    result = {}
    for key, group in groups.items():
        stats = score(group)
        baseline = groups.get(key.rsplit("/", 1)[0] + "/A", [])
        if baseline and [r["case"]["id"] for r in group] == [r["case"]["id"] for r in baseline]:
            delta = [
                a - b for row, base in zip(group, baseline) for a, b in zip(marks(row), marks(base))
            ]
            stats.update(gains=delta.count(1), losses=delta.count(-1))
        result[key] = stats
    return result


def variants(c):
    a, b, d = c["values"]
    yield "original", c
    yield "reverse", dict(c, reverse=True)
    yield "rename", dict(c, subject="Wren")
    yield "relabel", dict(c, fields=("fir", "oak", "elm", "pine"))
    yield "paraphrase", dict(c, fresh=not c["fresh"])
    yield "noise", dict(c, noise=True)
    yield "ending", dict(c, ending="Checked on Friday.")
    yield "swap", dict(c, values=[b, a, d])
    yield "missing", dict(c, values=[None, b, d])


def probe(cases, run):
    counts = defaultdict(Counter)
    witnesses = {}
    for c in cases:
        for name, variant in variants(c):
            row = run(variant, BOARD, name)
            if name == "original":
                base = row
            changed = row["answers"] != base["answers"]
            expected = row["expected"] != base["expected"]
            counts[name].update(
                records=1,
                correct=sum(marks(row)),
                changed=int(changed),
                appropriate=int(changed == expected),
            )
            shorter = name not in witnesses or len(str(row["packet"])) < len(
                str(witnesses[name]["packet"])
            )
            if shorter and (changed != expected or not all(marks(row))):
                witnesses[name] = row
    return {"results": counts, "failures": witnesses}


def rank(rows):
    s = score(rows)
    return (-s["accuracy"], s["tokens"])


def adapt(dev, validation, transfer, run, out, budget, replay=False):
    templates = ("D", "shared", "duplicate") if replay else ("001000", "011000", "101000", "101100")
    default = "D" if replay else BOARD
    history = []
    memory = {}
    for family in sorted({c["family"] for c in dev}):
        key = family + "/sender>reader"
        stats = {t: [] for t in templates}
        omissions = Counter()
        for case in dev + validation:
            if case["family"] != family:
                continue
            previous = min(templates, key=lambda t: rank(stats[t])) if stats[default] else default
            for t in templates:
                row = run(case, t, "train-" + t)
                stats[t].append(row)
                feedback = marks(row)
                for pos, index in ((0, 0), (2, 1)):
                    if not feedback[pos]:
                        omissions[case["fields"][index]] += 1
                history.append(
                    {
                        "edge": key,
                        "case": case["id"],
                        "template": t,
                        "chosen_before": previous == t,
                        "verified": feedback,
                        "tokens": row["tokens"],
                    }
                )
        val = {t: [r for r in rr if r["case"]["split"] == "validation"] for t, rr in stats.items()}
        allowed = [t for t in templates if score(val[t])["tokens"] <= budget * len(val[t])]
        if not allowed:
            raise ValueError(f"No paired template fits budget for {family}")
        winner = min(allowed, key=lambda t: rank(val[t]))
        # Keep each candidate's cost but sever the link between candidate and feedback.
        rng = random.Random(29)
        sham = Counter()
        for replies in zip(*val.values()):
            feedback = [sum(marks(r)) for r in replies]
            rng.shuffle(feedback)
            sham.update(dict(zip(templates, feedback)))
        sham_choice = min(allowed, key=lambda t: (-sham[t], score(val[t])["tokens"]))
        memory[key] = {
            "template": winner,
            "hint": next(iter(dict(omissions.most_common())), ""),
            "sham": sham_choice,
            "omissions": omissions,
            "validation": {t: score(rr) for t, rr in val.items()},
        }
    path = out / "seams.json"
    path.write_text(json.dumps(memory, indent=2))
    restored = json.loads(path.read_text())
    restart_differences = []
    for case in transfer:
        key = case["family"] + "/sender>reader"
        edge = memory[key]
        answers = {}
        for label, record in [
            ("fixed", {}),
            ("adaptive", edge),
            ("sham", dict(edge, template=edge["sham"])),
            ("reversed", memory.get(key.replace("sender>reader", "reader>sender"), {})),
            ("restart", restored[key]),
        ]:
            answers[label] = run(case, record.get("template", default), label)["answers"]
        if answers["restart"] != answers["adaptive"]:
            restart_differences.append(case["id"])
        if not replay:
            g = edge["template"]
            run(case, g[:4] + "1" + g[5:], "with_hint", edge["hint"])
    return {
        "history": history,
        "memory": memory,
        "restored": memory == restored,
        "restart_differences": restart_differences,
    }


def mutate(parent, rng):
    i = rng.randrange(len(parent))
    return parent[:i] + str(1 - int(parent[i])) + parent[i + 1 :], GENES[i]


def qualifies(new, old):
    s, b = score(new), score(old)
    diff = s["accuracy"] - b["accuracy"]
    return (
        (diff >= 0.05 - 1e-10 and s["tokens"] <= b["tokens"])
        or (diff >= 0 and s["tokens"] <= 0.8 * b["tokens"])
    ) and all(
        score([r for r in new if r["case"]["family"] == f])["accuracy"] + 0.05000001
        >= score([r for r in old if r["case"]["family"] == f])["accuracy"]
        for f in {r["case"]["family"] for r in old}
    )


def evolve(dev, validation, limit, run):
    bank = [f"{i:06b}" for i in range(64)]
    hints = {}
    for case in dev:
        row = run(case, BASE, "diagnose")
        family = case["family"]
        if family not in hints and not all(marks(row)):
            hints[family] = case["fields"][0 if not marks(row)[0] else 1]

    @lru_cache(None)
    def evaluate(g, split):
        return [
            run(c, g, split + "-" + g, hints.get(c["family"], ""))
            for c in (dev if split == "dev" else validation)
        ]

    def key(g, split="dev"):
        return rank(evaluate(g, split))

    results = []
    for seed in (11, 29, 47):
        rng = random.Random(seed)
        population = rng.sample(bank, 12)
        elite = []
        ancestry = []
        for generation in range(5):
            if generation:
                population = elite.copy()
                for _ in range(9):
                    parent = rng.choice(elite)
                    child, gene = mutate(parent, rng)
                    ancestry.append(
                        {"generation": generation, "parent": parent, "child": child, "gene": gene}
                    )
                    population.append(child)
            else:
                ancestry.extend({"generation": 0, "child": g} for g in population)
            elite = sorted(population, key=key)[:3]
        random_draws = random.Random(seed + 100).sample(bank, 48)
        control = sorted(random_draws, key=key)[:3]
        finalists = {
            "original": BASE,
            "board": BOARD,
            "random": min(control, key=lambda g: key(g, "validation")),
            "evolved": min(elite, key=lambda g: key(g, "validation")),
        }

        def logical_budget(candidates, finalists):
            training = [r for g in candidates for r in evaluate(g, "dev")]
            validation_rows = [r for g in finalists for r in evaluate(g, "validation")]
            rows = training + validation_rows
            return {
                "candidates": len(candidates),
                "cost": sum(r["tokens"] for r in rows),
                "calls": sum(len(r["calls"]) for r in rows),
            }

        results.append(
            {
                "seed": seed,
                "ancestry": ancestry,
                "random_draws": random_draws,
                "control": control,
                "evolved_budget": logical_budget([a["child"] for a in ancestry], elite),
                "random_budget": logical_budget(random_draws, control),
                "finalists": finalists,
            }
        )
    # All selection is complete before materializing any exam records.
    for event in results:
        tests = {}
        for seed in SEEDS:
            exam = list(generate("transfer", limit, seed))
            rr = {
                name: [
                    run(c, g, f"{event['seed']}-{seed}-{name}", hints.get(c["family"], ""))
                    for c in exam
                ]
                for name, g in event["finalists"].items()
            }
            tests[seed] = {
                "scores": {k: score(v) for k, v in rr.items()},
                "passed": qualifies(rr["evolved"], rr["original"]),
            }
        event.update(tests=tests, passed=sum(t["passed"] for t in tests.values()) >= 2)
    return {"hints": hints, "searches": results, "cache": evaluate.cache_info()._asdict()}
