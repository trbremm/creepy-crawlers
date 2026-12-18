"""Induce and challenge small descriptions of what a local operation preserves."""
from contextlib import contextmanager
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]


@contextmanager
def hive():
    """Only numeric observations cross the process boundary."""
    cmd = ["node", "--permission", "--allow-fs-read=pandora/cognition.cjs",
           "--allow-fs-read=docs/recursive-hive", "pandora/cognition.cjs"]
    with subprocess.Popen(cmd, cwd=ROOT, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          text=True, encoding="utf-8") as worker:
        def ask(size, examples):
            worker.stdin.write(json.dumps(dict(size=size, examples=examples))+"\n")
            worker.stdin.flush()
            return json.loads(worker.stdout.readline())
        try:
            yield ask
        finally:
            worker.stdin.close()
            worker.wait(timeout=10)


def effect(rule, mask):
    """A rule holds unless a minimal blocking combination is present."""
    if rule is None:
        return None
    return not any(mask & blocker == blocker for blocker in rule)


def compress(examples):
    loss = sorted({row["input"] for row in examples if not row["observed"]},
                  key=lambda m: (m.bit_count(), m))
    result = []
    for mask in loss:
        if effect(result, mask):
            result.append(mask)
    if any(effect(result, r["input"]) != r["observed"] for r in examples):
        return None
    return result


def candidates(models, mask, size):
    votes = {m != size and not m & mask for m in models}
    return next(iter(votes)) if len(votes) == 1 else None


def learn(fields, supply, ask, *, strategy="active", budget=None):
    """Use a callable measurement port. Never execute a command supplied in data."""
    if not 1 <= len(fields) <= 5 or len(set(fields)) != len(fields):
        raise ValueError("Choose one to five distinct binary changes")
    if strategy not in ("active", "repeat", "ordered"):
        raise ValueError("Unknown sampling rule")
    size = 1 << len(fields)
    budget = len(fields)+1 if budget is None else budget
    if not 0 <= budget <= size:
        raise ValueError("Invalid budget")
    history = []
    def observe(mask):
        result = supply(mask)
        if type(result) is not bool:
            raise ValueError("Missing or nonboolean measurement")
        history.append(dict(input=mask, observed=result))

    for step in range(budget):
        reply = ask(size, history)
        if strategy == "active":
            mask = 0 if not history else reply["ask"]
            if mask is None:
                break
        else:
            mask = step if strategy == "ordered" else 0
        observe(mask)
    reply = ask(size, history)
    hypotheses = reply["candidates"]
    forecast = [candidates(hypotheses, i, size) for i in range(size)]
    return dict(strategy=strategy, fields=fields, history=history, forecast=forecast,
                status=reply["status"], hypotheses=hypotheses, next=reply["ask"])


def challenge(study, supply):
    """Probe changes with no observed blocking subset, smallest first.

    Completeness is conditional on monotone loss. An independent exhaustive
    transfer sweep must check for interactions that restore a response.
    """
    history = list(study["history"])
    seen = {r["input"] for r in history}
    rule = compress(history)
    if len(seen) != len(history) or study["strategy"] != "active":
        raise ValueError("Challenge the active investigation only")
    size = len(study["forecast"])
    for mask in sorted(range(size), key=lambda m: (m.bit_count(), m)):
        if rule is None:
            break
        if mask not in seen and effect(rule, mask):
            observed = supply(mask)
            if type(observed) is not bool:
                raise ValueError("Missing observation")
            history.append(dict(input=mask, observed=observed))
            rule = compress(history)
    return dict(history=history, rule=rule, forecast=[effect(rule,i) for i in range(size)])


def grade(predictions, outcomes):
    if len(predictions) != len(outcomes) or any(type(x) is not bool for x in outcomes):
        raise ValueError("Incomplete test")
    return dict(total=len(outcomes), answered=sum(p is not None for p in predictions),
                correct=sum(p == y for p,y in zip(predictions, outcomes)),
                errors=[i for i,(p,y) in enumerate(zip(predictions,outcomes))
                        if p is not None and p != y])


def describe(rule, fields):
    if rule is None:
        return "Contradiction. No rule."
    if not rule:
        return "No blocking change observed."
    if rule == [0]:
        return "Even the unchanged input failed."
    return "Recall fails on " + " or ".join(
        " + ".join(f for i,f in enumerate(fields) if m & (1 << i)) for m in rule) + "."


def undo(rule, mask):
    """Minimum unit-cost changes to undo, with a stable numeric tie break."""
    if rule is None:
        return None
    options = (x for x in range(mask+1) if x & mask == x and effect(rule, mask ^ x))
    return min(options, key=lambda x: (x.bit_count(), x), default=None)


def remedies(rule, outcomes, probe):
    rows = []
    for mask, succeeded in enumerate(outcomes):
        if succeeded:
            continue
        change = undo(rule, mask)
        if change is None:
            rows.append(dict(input=mask, undo=None, restored=False))
            continue
        cost = change.bit_count()
        active = [1 << i for i in range(mask.bit_length()) if mask & (1 << i)]
        control = sum(active[:cost])
        smaller = [x for x in range(mask+1) if x & mask == x and x.bit_count() < cost
                   and outcomes[mask ^ x]]
        rows.append(dict(input=mask, undo=change, cost=cost, restored=probe(mask ^ change),
                         cheaper=smaller, control=control, controlRestored=probe(mask ^ control)))
    return rows
