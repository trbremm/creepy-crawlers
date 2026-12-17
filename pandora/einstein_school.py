"""Rebuild local Einstein with python -m pandora.einstein_school."""
import csv
import json
import random

from mendel import chomsky
from .cajal_school import SEEDS, digest, ROOT
from .chomsky_school import worker
from .einstein_time import HOME, EVENTS, encode, replay, report

GOAL = "Let's create a local Einstein"


def teacher(state, event):
    # Low bit is storage, middle bit the sampled reply, high bit the route lock.
    if event in ("0", "1"):
        return (state & 6) | int(event)
    if event == "read" and state < 4:
        return (state & 1) * 3
    if event == "route":
        return state | 4
    return state


def lessons(seed):
    rng = random.Random(seed)
    cells = [[s, t, teacher(s, e)] for s in range(8) for t, e in enumerate(EVENTS)]
    return [cell for _ in range(32) for cell in rng.sample(cells, len(cells))]


def archive():
    # Keep only timing, payload, initial bit and whether the handler accepted.
    # No read values, chosen questions, belief snapshots or actions go to the pupil.
    cases = {}
    path = ROOT / "agent_shelf/information/selector_deadline.csv"
    with path.open() as f:
        for row in csv.DictReader(f):
            if row["B"] != "1":
                continue  # equal outcomes cannot identify the selector
            events = [row["stale"]]
            for item in row["events"].split():
                key, _, value = item.partition("=")
                if key == "handler_read":
                    events.append("wait" if row["mode"] == "discard" else value)
                elif key == "decision_read" and "route" not in events:
                    events.append("read")
                elif key == "route_input":
                    events.append("route")
                elif key in ("send", "arrive", "commit"):
                    events.append("wait")
            expected = tuple(("close", "open").index(row[k]) for k in ("first", "second"))
            key = tuple(encode(events))
            if cases.setdefault(key, expected) != expected:
                raise ValueError("Ambiguous history")
    return cases


def fresh():
    rng = random.Random(1701)
    cases = {}
    for _ in range(200):
        events = [rng.choice("01"), "read"] + rng.choices(["0", "1", "wait", "read"], k=16)
        events.insert(rng.randrange(2, 19), "route")
        # Independent oracle based on the last write preceding the last usable read.
        writes = [(i, int(e)) for i, e in enumerate(events) if e in ("0", "1")]
        read = max(i for i, e in enumerate(events[:events.index("route")]) if e == "read")
        cases[tuple(encode(events))] = (max(w for w in writes if w[0] < read)[1], writes[-1][1])
    return cases


def school(seed):
    board = chomsky.grow(chomsky.write(seed))
    trials = lessons(seed)
    full, half = worker(board, [dict(lessons=trials), dict(lessons=trials[:640])])
    resumed, = worker(board, [dict(saved=half["state"], lessons=trials[640:])])
    if resumed["state"] != full["state"] or resumed["choices"] != full["choices"][640:]:
        raise ValueError("Training restart diverged")
    saved = resumed["state"]
    card = dict(board=digest(board), saved=saved, digest=digest(saved))
    path = HOME / f"{seed}.json"
    path.write_text(json.dumps(card, separators=(",", ":"))+"\n")
    restored = json.loads(path.read_bytes())["saved"]
    scores = {}
    for group, cases in [("archive", archive()), ("fresh", fresh())]:
        inputs = list(cases)
        jobs = [dict(histories=inputs, saved=restored), dict(histories=inputs),
                dict(histories=inputs, saved=restored, disconnect=True)]
        outputs = replay(board, jobs)
        repeated, = replay(board, jobs[:1])
        if repeated != outputs[0]:
            raise ValueError("Frozen replay diverged")
        scores[group] = dict(histories=len(inputs), trace=digest(repeated))
        for arm, traces in zip(("trained", "cold", "disconnected"), outputs, strict=True):
            scores[group][arm] = sum(report(t[-1]) == y and max(t) < 8
                                     for t, y in zip(traces, cases.values(), strict=True))
    return scores


if __name__ == "__main__":
    result = dict(goal=GOAL, genome=chomsky.write(), events=EVENTS,
                  scores={seed: school(seed) for seed in SEEDS})
    print(json.dumps(result["scores"], indent=2))
    (HOME / "scores.json").write_text(json.dumps(result, indent=2)+"\n")
