"""Compile pure Boolean hive requests into decision trees over stable replies."""
import argparse
from functools import lru_cache
import json

from . import language

EXAMPLE = "(!index & left) | (index & right)"


def table(source):
    tokens = language.lex(source)
    parse = language.LANG.parse([t[0] for t in tokens])
    if not parse["ok"]:
        raise ValueError(f"Bad expression at token {parse['at']}")
    ir = language.lower(parse["tree"], tokens)
    names = tuple(sorted(ir["inputs"]))
    if len(names) > 12 or ir["code"][ir["result"]][1] != "bool":
        raise ValueError("Use a Boolean result and at most twelve inputs")
    values = tuple(int(language.execute(ir, {n: bool(x & (1 << i)) for i, n in enumerate(names)}))
                   for x in range(1 << len(names)))
    return names, values


def spectrum(values):
    """Integer Walsh coefficients of the sign, then subset zeta of their power."""
    w = [1 - 2*v for v in values]
    bits = [1 << i for i in range(len(w).bit_length()-1)]
    for bit in bits:
        for x in range(len(w)):
            if x & bit:
                a, b = w[x ^ bit], w[x]
                w[x ^ bit], w[x] = a+b, a-b
    power = [a*a for a in w]
    for bit in bits:
        for x in range(len(w)):
            if x & bit:
                power[x] += power[x ^ bit]
    return w, power


def split(values, bit):
    return tuple(tuple(v for x, v in enumerate(values) if bool(x & bit) == b)
                 for b in (False, True))


def remaining(values):
    """Count senders still capable of changing this branch's answer."""
    _, power = spectrum(values)
    return sum(power[-1] != power[(len(values)-1) ^ (1 << i)]
               for i in range(len(values).bit_length()-1))


def plan(names, values, method="lookahead"):
    """Mean reads under uniform inputs. Ties follow supplied name order."""
    if method not in ("interaction", "single", "direct", "optimal", "lookahead"):
        raise ValueError("Unknown ranking")
    if len(set(names)) != len(names) or len(values) != 1 << len(names) or set(values)-{0, 1}:
        raise ValueError("Need one binary answer per assignment to distinct names")
    if len(names) > (8 if method == "optimal" else 12):
        raise ValueError("Too many inputs")

    @lru_cache(None)
    def visit(keys, y):
        if min(y) == max(y):
            return 0, int(y[0])
        bits = [1 << i for i in range(len(keys))]
        if method == "optimal":
            choices = bits
        else:
            if method == "direct":
                scores = [sum(v != y[x ^ b] for x, v in enumerate(y)) for b in bits]
            else:
                w, power = spectrum(y)
                scores = [w[b]**2 if method == "single" else power[-1]-power[(len(y)-1) ^ b]
                          for b in bits]
            tied = [b for b, score in zip(bits, scores) if score == max(scores)]
            if method == "lookahead" and len(tied) > 1:
                tied.sort(key=lambda b: sum(remaining(half) for half in split(y, b)))
            choices = tied[:1]
        candidates = []
        for b in choices:
            i = b.bit_length()-1
            rest = keys[:i]+keys[i+1:]
            (l, zero), (r, one) = [visit(rest, half) for half in split(y, b)]
            candidates.append((1+(l+r)/2, (keys[i], zero, one)))
        return min(candidates, key=lambda pair: pair[0])

    return visit(tuple(names), tuple(values))


def route(tree, ask):
    """Only invoked recipients are queried. Replies must be immutable bits."""
    while isinstance(tree, tuple):
        name, zero, one = tree
        reply = ask(name)
        if reply not in (0, 1):
            raise ValueError("Expected a binary reply")
        tree = one if reply else zero
    return tree


def batches(tree, ask_many, width):
    """Speculate up to width distinct requests per round, breadth first."""
    if type(width) is not int or width < 1:
        raise ValueError("Positive batch width required")
    memo = {}
    while isinstance(tree, tuple):
        pending = []
        queue = [tree]
        for branch in queue:
            if len(pending) >= width:
                break
            if isinstance(branch, tuple):
                name, zero, one = branch
                if name in memo:
                    queue.append(one if memo[name] else zero)
                else:
                    if name not in pending:
                        pending.append(name)
                    queue.extend((zero, one))
        answers = ask_many(tuple(pending))
        if set(answers) != set(pending) or any(v not in (0, 1) for v in answers.values()):
            raise ValueError("Expected one bit per recipient")
        memo.update(answers)
        while isinstance(tree, tuple) and tree[0] in memo:
            name, zero, one = tree
            tree = one if memo[name] else zero
    return tree


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("expression", nargs="?", default=EXAMPLE)
    parser.add_argument("--bits", help="Replies in sorted name order")
    parser.add_argument("--width", type=int, default=1, help="Maximum parallel requests per round")
    args = parser.parse_args()
    names, values = table(args.expression)
    w, power = spectrum(values)
    cost, tree = plan(names, values)
    report = dict(names=names, mean_reads=cost, tree=tree,
                  single=[w[1 << i] for i in range(len(names))],
                  influence=[1-power[(len(values)-1) ^ (1 << i)]/power[-1] for i in range(len(names))])
    if args.bits is not None:
        if len(args.bits) != len(names) or set(args.bits)-set("01"):
            parser.error(f"Supply one bit each for {names}")
        trace = []

        def ask_many(batch):
            trace.append(batch)
            return {n: int(args.bits[names.index(n)]) for n in batch}

        report.update(answer=batches(tree, ask_many, args.width), rounds=trace)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
