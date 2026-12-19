"""Learn small external examiners from pinned pupils. No creature reads this file."""
from itertools import product, permutations
import json
import random

from . import ROOT

# Only these installed data and operations may supply lessons.
PORTS = {"position": ("rail", ("AB", "BA"), "pandora/selective.py"),
         "event": ("meaning", ("ordinary", "reverse"), "pandora/meaning.py")}
PARTS = {"Ouroboros", "Voice tissue", "Mendel", "Pandora"}
COMMON = {"mendel/return_seams.py", "volumes/selective.mjs", "pandora/selective.mjs"}
SEEDS = (11, 29)
TAGS = ("change", "repeat", "equal", "unequal")


def anchors(port):
    folder, _, source = PORTS[port]
    return COMMON | {source, f"ouroboros/{folder}/scores.json"}


def checkpoint(port, seed, dialect):
    return f"ouroboros/{PORTS[port][0]}/{seed}-{dialect}.json"


def evidence(port):
    return anchors(port) | {"ouroboros/return-seams.json", "pandora/selective.py",
                            "volumes/return_seams.mjs", "volumes/voice.mjs"} | {checkpoint(port, s, d) for s in SEEDS for d in PORTS[port][1]}


def hypotheses(port):
    if port == "position":
        return [dict(zip("AB", hops)) for hops in product(range(3), repeat=2)]
    return [dict(zip("KMPR", tags)) for tags in permutations(TAGS)]


def read(model, stream, cue):
    """External readout from a packed observation history and an inferred cue table."""
    if len(stream) < 2 or any(type(x) is not int or not 0 <= x < 8 for x in stream):
        raise ValueError("Need at least two observations in 0..7")
    if set(model) == set("AB"):
        i = len(stream) - 1 - sum(model[c] for c in cue)
    else:
        tag = model[cue]
        for i in range(len(stream)-1, 0, -1):
            old = stream[i-1] >> 1
            predicates = ("change" if old != stream[i] >> 1 else "repeat",
                          "equal" if old in (0, 3) else "unequal")
            if tag in predicates:
                break
        else:
            return [None]*3
    if i < 1:
        return [None]*3
    return [stream[i-1] >> 2, (stream[i-1] >> 1) & 1, stream[i] & 1]


def infer(port, examples):
    surviving = [m for m in hypotheses(port)
                 if all(read(m, stream, cue) == answer for stream, cue, answer in examples)]
    if len(surviving) != 1:
        raise ValueError(f"{port}: {len(surviving)} consistent readers")
    return surviving[0]


def trials(port, seed, dialect, epoch):
    from pandora.selective import worker, history
    state = json.loads((ROOT/checkpoint(port, seed, dialect)).read_bytes())
    # Founder 11 and the short histories teach. Founder 29 and longer histories
    # never participate in selection. Recheck the first panel on every cycle.
    rng = random.Random(97123 + seed + epoch * 1009)
    rows = []
    for n in ((6, 7) if seed == SEEDS[0] else (9, 15, 23)):
        for j in range(5):
            stream, _ = history(rng, n+1, repeated=j == 0)
            if port == "event":
                if j == 1:
                    stream = [0]*(n+2)
                rows.append(dict(stream=stream[:-1], append=stream[-1:], cues=list("KMPR")))
            else:
                cues = ["", "A", "B", "AA", "AB"]
                rows.append(dict(stream=stream[:-1], extra=stream[-1],
                                 cues=cues, shifted=cues))
    replies = worker(state["gene"], saved=state,
                     **{"queries" if port == "event" else "trials": rows})
    for q, reply in zip(rows, replies, strict=True):
        if not reply["intact"]:
            raise ValueError("Reading changed stored state")
        appended = q["stream"] + (q["append"] if port == "event" else [q["extra"]])
        after = reply["shifted" if port == "event" else "after"]
        if after != reply["resumed"]:
            raise ValueError("Restart changed the answer")
        for i, cue in enumerate(q["cues"]):
            yield q["stream"], cue, reply["answers"][i], appended, after[i], reply["cut"][i]


def check(model, opposite, cases):
    count = cut = swap = silent = 0
    for stream, cue, label, appended, after, disconnected in cases:
        if read(model, stream, cue) != label or read(model, appended, cue) != after:
            raise ValueError("Held-out or appended answer changed")
        count += 1
        silent += label == [None]*3
        cut += label != disconnected
        swap += read(opposite, stream, cue) != label
    if not cut or not swap:
        raise ValueError("No separation from cut or reversed lessons")
    return dict(queries=count, appended=count, silent=silent,
                cut_disagreements=cut, reversed_disagreements=swap)


def learn(port, epoch):
    a, b = PORTS[port][1]
    rules = {d: infer(port, [r[:3] for r in trials(port, SEEDS[0], d, 0)]) for d in (a, b)}
    checks = {}
    for d, opposite in ((a, b), (b, a)):
        checks[d] = [check(rules[d], rules[opposite], trials(port, SEEDS[1], d, e))
                     for e in sorted({0, epoch})]
    return dict(rules=rules, checks=checks, training_seed=SEEDS[0], test_seed=SEEDS[1])


def recall(report, key, dialect, cue, stream):
    """Use a promoted examiner only within its tested observation protocol."""
    row = report["studies"][key]
    reader = report["learning"]["readers"][row["examiner"]]
    if row["examiner"] == "position":
        cue = "" if cue == "NOW" else cue
        if cue not in ("", "A", "B", "AA", "AB"):
            raise ValueError("Untested position cue")
    if not stream or len(stream) > 25 or stream[0] % 2:
        raise ValueError("Use up to 25 observations starting with an even value")
    for x, y in zip(stream, stream[1:]):
        if (x >> 1 ^ y >> 1) & (1 << (y & 1)):
            raise ValueError("The untouched eye changed")
    rule = reader["rules"][dialect]
    if row["examiner"] == "position" and sum(rule[c] for c in cue) >= len(stream)-1:
        raise ValueError("Position before first touch")
    return dict(snapshot=report["snapshot"], study=key, dialect=dialect,
                answer=read(rule, stream, cue), scope="external examiner")
