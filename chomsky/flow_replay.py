"""Run from the repository root with python -m chomsky.flow_replay."""
from itertools import permutations
import json
from pathlib import Path
import subprocess
import sys

from .flow import EXAMPLE, batches, plan, route, table

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "agent_shelf/information"


def selector(depth, start=0):
    if not depth:
        return f"report{start}"
    a = selector(depth-1, start)
    b = selector(depth-1, start+(1 << (depth-1)))
    return f"((!key{depth} & {a}) | (key{depth} & {b}))"


def check(names, y, method):
    cost, tree = plan(names, y, method)
    count = 0
    for x, answer in enumerate(y):
        path = []

        def ask(name):
            path.append(name)
            return (x >> names.index(name)) & 1

        if route(tree, ask) != answer or len(set(path)) != len(path):
            raise ValueError((method, x, path))
        count += len(path)
    if count != cost*len(y):
        raise ValueError("Cost mismatch")
    return cost, tree


def cube():
    misses = {}
    totals = {}
    for mask in range(256):
        y = tuple((mask >> i) & 1 for i in range(8))
        results = {m: check(("a", "b", "c"), y, m)
                   for m in ("single", "interaction", "direct", "lookahead", "optimal")}
        if results["interaction"] != results["direct"]:
            raise ValueError(mask)
        for method, (cost, _) in results.items():
            totals[method] = totals.get(method, 0) + cost/256
            if cost > results["optimal"][0]:
                misses.setdefault(method, []).append(mask)
    return dict(mean=totals, suboptimal_masks=misses)


def archive():
    # Keep the older bench's bare sibling imports out of the compiler.
    worker = """
import dialogue as d
import json
g = json.loads(open("dialogue.json").read())["selection"]["best"]
rows = list(d.cases(d.doubt.ROOT, d.doubt.GROUPS))
print(json.dumps([(d.target(b), r, *d.trials(g)[r]) for _, _, b, r in rows]))
"""
    rows = json.loads(subprocess.check_output([sys.executable, "-B", "-c", worker], cwd=ARCHIVE))
    names, y = table(EXAMPLE)
    report = {}
    for method in ("broadcast", "single", "interaction", "lookahead", "swapped", "original"):
        _, tree = plan(names, y, method if method in ("single", "interaction") else "lookahead")
        correct = reads = changed = rounds = 0
        recipients = dict.fromkeys(names, 0)
        for target, replies, original, original_reads in rows:
            index, left, right = replies
            mail = dict(index=index, left=left, right=right)
            path = []

            def ask(name):
                path.append(name)
                return mail[name]

            if method == "broadcast":
                path = list(names)
                answer = replies[1+index]
            elif method == "original":
                answer = original
                reads += original_reads
                rounds += original_reads
            else:
                if method == "swapped":
                    mail["index"] ^= 1
                answer = route(tree, ask)
            for name in path:
                recipients[name] += 1
            rounds += 1 if method == "broadcast" else len(path)
            reads += len(path)
            correct += answer == target
            changed += answer != original
        report[method] = dict(correct=correct, reads=reads, rounds=rounds, changed=changed,
                              recipients=recipients if method != "original" else None)
    return dict(n=len(rows), routes=report)


def traffic(names, y, width):
    _, tree = plan(names, y)
    rounds = reads = 0
    for x, expected in enumerate(y):
        sent = []

        def send(batch):
            sent.append(batch)
            return {n: (x >> names.index(n)) & 1 for n in batch}

        if batches(tree, send, width) != expected:
            raise ValueError("Speculation changed the answer")
        rounds += len(sent)
        reads += sum(map(len, sent))
    return dict(width=width, reads=reads/len(y), rounds=rounds/len(y))


def run():
    scaled = {}
    for depth in (1, 2, 3):
        names, y = table(selector(depth))
        costs = {m: check(names, y, m)[0] for m in ("single", "interaction", "direct", "lookahead")}
        scaled[2**depth] = dict(broadcast=len(names), assignments=len(y), **costs,
                                batches=[traffic(names, y, width)
                                         for width in sorted({1, depth, len(names)})])
    relabel = {}
    for a, b, c in permutations("abc"):
        names, y = table(f"(!{a} & {b}) | ({a} & {c})")
        relabel[a+b+c] = {m: check(names, y, m)[0] for m in ("interaction", "lookahead")}
    y = tuple((322 >> i) & 1 for i in range(16))
    failure = {m: check(tuple("abcd"), y, m) for m in ("lookahead", "optimal")}
    return dict(archive=archive(), scaled=scaled, cube=cube(), relabel=relabel,
                four_bit_mask_322=failure)


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
