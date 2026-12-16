"""Decoder and answer checks after lookup choices are frozen."""

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

from .blind import EXAM, LESSON, SYSTEM, TEACH, cases, chat_prompt, question
from .fringes import compile_contexts, grow, stream
from .growth import fingerprint


def reference(row):
    viable = [key for key, v in row["values"].items() if v == row["target"]]
    return (viable[0], "unique") if len(viable) == 1 else ("?", "both" if viable else "neither")


def address(row, choice):
    if choice == "?":
        return None
    return row["swap"] ^ int(choice == "B")


def report(rows, answers):
    scores = defaultdict(Counter)
    grouped = defaultdict(list)
    for row in rows:
        wanted, kind = reference(row)
        actual = row["choice"]
        key = address(row, actual)
        scores[kind]["total"] += 1
        scores[kind]["correct"] += actual == wanted
        scores[kind]["pass"] += actual == "?"
        scores["choices"][actual] += 1
        scores["all"]["total"] += 1
        scores["all"]["correct"] += wanted == actual
        if row["goal"] in ("X", "Y"):
            column = int(row["goal"] == "Y")
            grouped[row["i"], column].append(key == column)
            scores["binding"]["total"] += 1
            scores["binding"]["correct"] += key == column
            scores["binding"]["abstain"] += key is None
            scores["binding"]["wrong"] += key is not None and key != column
            for i, pair in enumerate(EXAM):
                scores["downstream"]["total"] += 1
                scores["downstream"]["answered"] += key is not None
                scores["downstream"]["correct"] += key is not None and answers[key][i] == str(
                    pair[column]
                )
        else:
            scores["challenge"]["total"] += 1
            scores["challenge"]["abstain"] += key is None
    scores["robust"]["total"] = len(grouped)
    scores["robust"]["correct"] = sum(all(v) for v in grouped.values())
    return dict(scores)


def retry(rows):
    """Replay the same assignment with a second verification only after abstention."""
    lookup = {(r["i"], r["goal"], r["swap"], r["reverse"]): r for r in rows}
    counts = [Counter(), Counter()]
    for r in rows:
        if r["i"] not in (0, 4, 5) or r["goal"] == "neither":
            continue
        for goal in ("X", "Y") if r["goal"] == "tie" else (r["goal"],):
            choice = r["choice"]
            for step, count in enumerate(counts):
                if step and choice == "?":
                    choice = lookup[1, goal, r["swap"], r["reverse"]]["choice"]
                key = address(r, choice)
                count[
                    "pass" if key is None else "correct" if key == int(goal == "Y") else "wrong"
                ] += 1
    return counts


def audit(folder):
    def read(name):
        return json.loads((folder / name).read_text())

    def lines(name):
        return [json.loads(v) for v in (folder / name).read_text().splitlines()]

    training = read("training.json")
    rows = read("choices.json")
    exam = read("exam.json")
    if fingerprint(folder / "choices.json") != exam["frozen"]:
        raise ValueError("Frozen decisions changed")
    data = stream(11)
    contexts = compile_contexts(grow(data[:384], data[384:512], "uniform"), data)
    calls = lines("calls.jsonl")
    probes = iter(r for r in calls if r["role"] == "probe")
    for inputs, outputs in ((TEACH, training["reads"]), (EXAM, exam["answers"])):
        for j in (0, 1):
            for i, ((x, y), answer) in enumerate(zip(inputs, outputs[j], strict=True)):
                call = next(probes)
                prompt = contexts[j]["prompt"] + question(("", "field", "moss", x, y, None))
                if call["params"]["prompt"] != prompt or call["text"].strip() != answer:
                    raise ValueError("Memory transcript mismatch")
                if i == 0 and call["timings"]["cache_n"] != training["snapshots"][j]["tokens"]:
                    raise ValueError("Prefix not restored")
    if next(probes, None) is not None:
        raise ValueError("Surplus probes")
    selectors = lines("selector.jsonl")
    result = {"physical_calls": len(calls) + len(selectors), "selector_calls": len(selectors)}
    base = list(cases(training["reads"]))
    for mode, examples in (("bare", ""), ("examples", LESSON)):
        selected = [r for r in rows if r["mode"] == mode]
        for case, row in zip(base, selected, strict=True):
            call = selectors[row["call"]]
            if (
                any(row[k] != v for k, v in case.items())
                or call["answer"] != row["choice"]
                or call["params"]["prompt"] != chat_prompt(SYSTEM, examples + case["item"])
            ):
                raise ValueError("Selector evidence mismatch")
        result[mode] = report(selected, exam["answers"])
    for mode, choose in (
        ("first", lambda r: "B" if r["reverse"] else "A"),
        ("exact", lambda r: reference(r)[0]),
        (
            "supplied",
            lambda r: (
                "?" if r["goal"] not in ("X", "Y") else "AB"[r["swap"] ^ int(r["goal"] == "Y")]
            ),
        ),
    ):
        result[mode] = report([dict(r, choice=choose(r)) for r in base], exam["answers"])
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    print(json.dumps(audit(p.parse_args().folder), indent=2))
