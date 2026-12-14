"""Falsify a frozen post-silence diagnosis. Every word starts cold."""
from collections import Counter
from functools import cache
import json
from pathlib import Path

from cambrian.inquiry import Scientist
from echo_selector.replay import fixture, frozen, subject
from ouroboros.question import words
from scavenger.challenge import choose
from scavenger.grow import HERE, network
from scavenger.transfer import stream

ROOT = HERE.parent
saved = json.loads((ROOT / "ouroboros/evidence.json").read_text())
echo = network(saved["examples"]["echo"]["child"]["genome"]["cells"], "x",
               {"pick": saved["grammar"]["gates"]["pick"]["table"]})


@cache
def forecast(k, w):
    if k == "still":
        return "0" * len(w)
    inputs = forecast(k-1, w) if k > 1 else w
    return "".join(map(str, stream(echo, "x", map(int, inputs))))


def frozen_cases():
    data = json.loads((ROOT / "echo_selector/evidence.json").read_text())
    live, traces, _ = fixture()
    cases = {}
    for group in ("trace", "outside"):
        for event in data[group]["method"]["paths"]:
            target = event["target"]
            mind = Scientist(live)
            for w, reply, left in event["path"]:
                assert subject(target, w) == reply
                assert mind.observe(dict(zip(live, traces[w])), reply) == tuple(left)
            if mind.live:
                guess, = mind.live
                cases[target] = (guess, tuple((w, y) for w, y, _ in event["path"]))
    assert len(cases) == 34
    initial = saved["examples"]["long"]["child"]["probes"]
    for k in [*live, *words(5), *words(6)]:
        assert all(subject(k, w)[-1] == str(y) for w, y in initial)
    return cases


def consistent(k, path):
    return all(subject(k, w) == y for w, y in path)


def challenge(target, guess, w):
    # The receiver tests the entire reply. Empty means the diagnosis failed.
    return not Scientist((guess,)).observe({guess: forecast(guess, w)}, subject(target, w))


def panel_choice(guess, path, split):
    # Supply a rival family explicitly. Only predicted replies enter selection.
    panel = [k for k in words(5) if consistent(k, path)]
    assert not [k for k in ("still", *range(1, 7)) if k != guess and consistent(k, path)]
    menu = words(7)
    scores = {}
    for start in range(0, len(menu), 8):
        batch = menu[start:start+8]
        # The original chooser takes eight terminal bits per model. The adapter
        # filters prior observations before batching. It allows repeat probes.
        def bits(k):
            return [int(subject(k, w)[-1]) for w in batch]

        pred = [int(forecast(guess, w)[-1]) for w in batch]
        i, counts = choose([], pred, [bits(k) for k in panel], split)
        scores[batch[i]] = counts[i]
    terminal = max(scores, key=scores.get)

    def differs(k, w):
        return any(split[int(a), int(b)] for a, b in zip(forecast(guess, w), subject(k, w)))

    full = max(menu, key=lambda w: sum(differs(k, w) for k in panel))
    return {"rivals": panel, "terminal": terminal, "full": full}


def cover(keys):
    # An Euler trail spells overlapping five-bit windows. Start where the
    # removed observed edges finish. Check all required edges independently.
    edges = {p: [] for p in words(4)}
    for k in sorted(keys, reverse=True):
        edges[k[:-1]].append(k[1:])
    stack = ["0000"]
    trail = []
    while stack:
        edge = edges[stack[-1]]
        if edge:
            stack.append(edge.pop())
        else:
            trail.append(stack.pop())
    word = trail[-1] + "".join(node[-1] for node in reversed(trail[:-1]))
    assert len(word) == len(keys)+4 and {word[i:i+5] for i in range(len(keys))} == set(keys)
    return word


def main():
    cases = frozen_cases()
    groups = list(dict.fromkeys(cases.values()))

    def grade(policy):
        hits = []
        alarms = []
        ticks = 0
        for target, (guess, path) in cases.items():
            w = policy(guess, path)
            ticks += len(w)
            if challenge(target, guess, w):
                (alarms if target == guess else hits).append(target)
        assert not alarms
        return dict(rejected=hits, alarms=alarms, ticks=ticks)

    repeat = grade(lambda g, p: p[-1][0])
    assert not repeat["rejected"]
    fixed = {w: grade(lambda g, p: w)["rejected"] for w in words(7)}
    best = max(fixed, key=lambda w: len(fixed[w]))
    split = frozen()[2]
    choices = {g: panel_choice(g, p, split) for g, p in groups}
    assert len(choices) == len(groups) == 4
    long = cover(choices["still"]["rivals"])
    # A constant-off pair decision scores every challenge zero. The first
    # menu entry then wins, whose measured fixed rejection set is empty.
    for g, p in groups:
        cut = panel_choice(g, p, dict.fromkeys(split, 0))
        assert cut["terminal"] == cut["full"] == "0000000"
    assert not fixed["0000000"]
    arms = {"repeat": repeat, "repeat7": grade(lambda g, p: "1000000"),
            "complement": grade(lambda g, p: "0111111"), "best": grade(lambda g, p: best),
            "terminal": grade(lambda g, p: choices[g]["terminal"]),
            "full": grade(lambda g, p: choices[g]["full"]),
            "long": grade(lambda g, p: long), "constant": grade(lambda g, p: "0"*len(long))}
    print("best", best, "long", long, "choices", choices)
    print("histogram", Counter(map(len, fixed.values())))
    for arm, result in arms.items():
        print(arm, len(result["rejected"]), result["ticks"])
    # Hold the original acquisition and both fixed challenges still. Match new
    # subjects to complete archived paths, including the early finish branches.
    fresh = {}
    for k in words(6):
        matches = [g for g, path in groups if consistent(k, path)]
        assert len(matches) <= 1
        if matches:
            g, = matches
            fresh[k] = [g, challenge(k, g, best), challenge(k, g, long)]
    print("width six", len(fresh), Counter(v[0] for v in fresh.values()),
          [sum(v[i] for v in fresh.values()) for i in (1, 2)])
    data = json.dumps(dict(best=best, long=long, choices={str(g): choices[g] for g in choices},
                           fixed=fixed, arms=arms, fresh=fresh), sort_keys=True, indent=2)+"\n"
    out = Path(__file__).with_name("evidence.json")
    if out.exists():
        assert out.read_text() == data
    else:
        out.write_text(data)


if __name__ == "__main__":
    main()
