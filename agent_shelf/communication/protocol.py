"""Six independent switches. The reference codec never sees an answer key."""

import json
from collections import defaultdict
from itertools import product
from pathlib import Path

from .cases import source, task
from .live import GRAMMAR, PROMPTS, RECEIVE, missing_lane

GENES = ("wording", "reverse", "paired", "relative", "memory", "recover")
BASE = "000000"
BOARD = "101000"


def transmit(case, genome, call=None, hint=""):
    wording, reverse, paired, relative, memory, recover = map(int, genome)
    evidence = source(dict(case, reverse=bool(reverse) ^ case.get("reverse", False)))
    calls = []

    def ask(system, text, receiver=False):
        result = call(system, text, 24 if receiver else 48, GRAMMAR if receiver else None)
        calls.append(result)
        return result["answer"]

    names = case["fields"][:3]
    facts = dict(zip(names, case["values"]))
    available = [n for n in names if facts[n] is not None]
    if reverse ^ case.get("reverse", False):
        available.reverse()
    if memory and hint in available:
        available.remove(hint)
        available.insert(0, hint)
        evidence += f"\nKeep {hint} explicit."
    role = ("C" if relative else "B") if wording else ("relation" if relative else "A")

    # Explicit reference channels have bounded capacity, independent of the model.
    def encode(keys):
        return {k: facts[k] for k in keys}

    x, y, _ = names
    if call:
        packet = ask(PROMPTS[role], evidence)
        if paired:
            packet += "\n" + ask(PROMPTS["literal" if relative else "relation"], evidence)
    else:
        packet = encode(available[: 1 + wording])
        if relative and len(available) > 1:
            a, b = available[:2]
            packet = {f"{b}-{a}": facts[b] - facts[a]}
            if wording:
                packet[a] = facts[a]
        if paired and available:
            packet.update(encode(available[-1:]))
    questions, expected = task(case)

    def receive(text):
        if call:
            return ask(RECEIVE, text + "\n" + "\n".join(questions), True).split()
        decoded = dict(text)
        for key, d in text.items():
            if "-" in key:
                b, a = key.split("-")
                if a in decoded:
                    decoded[b] = decoded[a] + d
                elif b in decoded:
                    decoded[a] = decoded[b] - d
        u, v = decoded.get(x), decoded.get(y)
        return [
            str(decoded.get(x, "UNKNOWN")),
            "UNKNOWN" if None in (u, v) else ("YES" if u > v else "NO"),
            str(decoded.get(y, "UNKNOWN")),
            str(decoded.get(names[2], "UNKNOWN")) if case.get("check_present") else "UNKNOWN",
        ]

    initial = answers = receive(packet)
    request = missing_lane(initial, names) if recover else None
    if request:
        reply = facts[request]
        if call:
            answers = receive(
                packet + f"\nRead {request}: {reply if reply is not None else 'UNKNOWN'}"
            )
        else:
            answers = receive({**packet, **({request: reply} if reply is not None else {})})
    cost = (
        sum(r["inputs"] + r["outputs"] for r in calls) if call else len(packet) + 2 * bool(request)
    )
    return {
        "case": case,
        "mode": genome,
        "packet": packet,
        "evidence": evidence,
        "questions": questions,
        "expected": expected,
        "answers": answers,
        "initial": initial,
        "request": request,
        "tokens": cost,
        "calls": [r["key"] for r in calls],
    }


def languages(cases):
    # Finite, human-readable codec audit. A reference is charged only if requested.
    report = {}
    for mode in ("relative", "anchor", "literal"):
        groups = defaultdict(set)
        recovered = translated = total = words = reads = 0
        for case in cases:
            a, b, c = case["values"]
            for original in ((a, b, c), (a + 1, b + 1, c + 1), (case["change"], b, c)):
                u, v, w = original
                wire = {
                    "relative": (v - u, w - u),
                    "anchor": (u, v - u, w - u),
                    "literal": original,
                }[mode]
                groups[wire].add(original)
                words += len(wire)
                total += 1
                reads += int(mode == "relative")
                anchor = u if mode == "relative" else wire[0]
                decoded = (
                    wire if mode == "literal" else (anchor, anchor + wire[-2], anchor + wire[-1])
                )
                recovered += int(decoded == original)
                # Independent field orders, translated by semantic label.
                names = case["fields"][:3]
                other = dict(zip(reversed(names), reversed(decoded)))
                translated += int(tuple(other[k] for k in names) == original)
        report[mode] = {
            "total": total,
            "collisions": sum(len(g) > 1 for g in groups.values()),
            "ambiguous_states": sum(len(g) for g in groups.values() if len(g) > 1),
            "recovered": recovered,
            "translated": translated,
            "words": words,
            "reads": reads,
        }
    return report


def dialect_replay():
    """Translate after one edit, score three pair relations after another."""
    path = Path(__file__).resolve().parents[2] / "transformer_shelf/dialect139/report.json"
    archive = json.loads(path.read_text())
    results = {}
    for pair, scores in archive["transfers"].items():
        a, b = [archive["teams"][name] for name in pair.split("-")]
        mapping = dict(zip(a["w"][:4], b["w"][:4]))
        if len(mapping) != 4 or len(set(mapping.values())) != 4:
            raise ValueError("Dialect collision during calibration")
        counts = {"raw": 0, "translated": 0}
        for world, first, second in product(range(4, 8), range(3), range(3)):
            edited = world ^ (4 >> first) ^ (4 >> second)
            x, y, z = [(edited >> i) & 1 for i in (2, 1, 0)]
            expected = (x ^ y, x ^ z, y ^ z)
            symbol = a["u"][a["w"][world]][first]
            for name, lane in (("raw", symbol), ("translated", mapping[symbol])):
                read = b["r"][b["u"][lane][second]]
                counts[name] += sum(v == w for v, w in zip(read, expected))
        if any(scores[k] != v for k, v in counts.items()):
            raise ValueError("Archived dialect scores changed")
        results[pair] = dict(counts, total=108, mapping=mapping)
    return results
