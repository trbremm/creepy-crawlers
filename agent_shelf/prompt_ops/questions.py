"""Choose continuation reads from observed answer classes, on frozen transcripts."""
from collections import Counter
import json

from .machine import program, records, run
from .surfaces import NAMES, ask, cases


def split(rows, index):
    return {b: [r for r in rows if r[index] == b] for b in sorted({r[index] for r in rows})}


def plan(rows, order=(2, 3), adaptive=True):
    """First two calls are mandatory. Only charge additional calls here."""
    if len(set(rows)) == 1:
        return 0, rows[0]
    options = []
    for i in order if adaptive else order[:1]:
        children, cost = {}, len(rows)
        for b, subset in split(rows, i).items():
            price, children[b] = plan(subset, tuple(j for j in order if j != i), adaptive)
            cost += price
        options.append((cost, (i, children)))
    return min(options, key=lambda x: x[0])


def fit(rows, **kwargs):
    return {bits: plan([r for r in rows if r[:2] == bits], **kwargs)[1]
            for bits in sorted({r[:2] for r in rows})}


def replay(tree, group, scene, fallback=False):
    bank = records()
    names = group.split()
    prompts = [ask(scene, name) for name in names[:2]]
    bits = tuple(int(bank[p]["logit"] > 0) for p in prompts)
    node = tree.get(bits)
    answers = {}
    def continuation(i):
        first = i-2
        prompt = prompts[first] + str(bits[first]) + "\n" + ask([], names[1-first])
        prompts.append(prompt)
        return int(bank[prompt]["logit"] > 0)

    while node and len(node) == 2:
        i, children = node
        answers[i] = continuation(i)
        node = children.get(answers[i])
    if node is None and fallback:
        for i in (2, 3):
            if i not in answers:
                answers[i] = continuation(i)
        return (*bits, answers[2], answers[3]), len(prompts)
    return node, len(prompts)


def data(group):
    for _, scene in cases(group):
        def read(reverse):
            return run(program(shared=True, reverse=reverse), scene, group.split())["state"]
        ab, ba = read(False), read(True)
        yield group, scene, (ab["u"], ba["v"], ab["v"], ba["u"])


def score(tree, cases):
    calls, outcomes, first = Counter(), Counter(), None
    for group, scene, row in cases:
        answer, cost = replay(tree, group, scene)
        calls[cost] += 1
        status = "unknown" if answer is None else "exact" if answer == row else "wrong"
        outcomes[status] += 1
        if status != "exact" and first is None:
            first = (scene, row, answer)
    return dict(calls=calls, total=sum(k*v for k,v in calls.items()), outcomes=outcomes, first=first)


def holdout(items):
    """Hide all eight assignments in one ordering. No labels from that order in the tree."""
    counts = Counter()
    for group, scene, row in items:
        order = tuple(k for k, _ in scene)
        train = [r for _, other, r in items if tuple(k for k, _ in other) != order]
        guess, calls = replay(fit(train), group, scene)
        if guess is None:
            counts["fallback"] += 1
            actual, calls = replay(fit(train), group, scene, fallback=True)
            if actual != row or calls != 4:
                raise AssertionError(scene)
        elif guess != row:
            counts["silent"] += 1
        counts["calls"] += calls
    return counts


def experiment():
    groups = {g: list(data(g)) for g in NAMES}
    groups["pooled"] = sum(groups.values(), [])
    source = fit([r for _, _, r in groups[NAMES[0]]])
    result = {}
    for g, items in groups.items():
        rows = [r for _, _, r in items]
        local = fit(rows)
        fixed = [score(fit(rows, order=o, adaptive=False), items)["total"] for o in ((2,3),(3,2))]
        result[g] = dict(classes=len(set(rows)), fixed=fixed, local=score(local, items),
                         transfer=score(source, items))
    for i, group in enumerate(NAMES):
        items = groups[group]
        wrong = fit([r for _, _, r in groups[NAMES[(i+1) % len(NAMES)]]])
        result[group]["rotated"] = score(wrong, items)
        result[group]["holdout"] = holdout(items)
        # With no continuation-based decision, read both unless already certain.
        result[group]["both_or_none"] = sum(2 if len({r for _, _, r in items
                                                     if r[:2] == row[:2]}) == 1 else 4
                                            for _, _, row in items)
    return result


if __name__ == "__main__":
    print(json.dumps(experiment(), indent=2))
