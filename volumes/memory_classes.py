"""Exact future-output classes for small finite scalar schedules."""

from collections import deque

from .engine import encoded, prepare


def transition(program, names):
    """Keep a newest-first queue for each delayed operand, including its own fill."""
    width, _, steps, _, outputs = prepare(program, [])
    slots = [program["inputs"][name][0] for name in names]
    delays = [(src, delay, fill) for _, _, args in steps for src, delay, fill in args if delay]
    start = tuple((fill,) * delay for _, delay, fill in delays)

    def step(state, row):
        now = [None] * width
        for slot, value in zip(slots, row):
            now[slot] = value
        queues = iter(state)
        for dest, fn, args in steps:
            now[dest] = fn(*(next(queues)[-1] if delay else fill if src < 0 else now[src]
                             for src, delay, fill in args))
        after = tuple((now[src],) + queue[:-1] for (src, _, _), queue in zip(delays, state))
        return after, tuple(encoded(now[i]) for i in outputs)

    return start, step, slots


def explore(programs, names, alphabet, limit=10000):
    """Disjoint union, with a shortest path from each program's cold start."""
    names, alphabet = tuple(names), tuple(alphabet)
    if not programs or not alphabet or len(set(names)) != len(names):
        raise ValueError("Expected programs, a nonempty alphabet and unique input names")
    edges, paths, roots = {}, {}, {}
    contract = None
    for label, program in programs.items():
        if set(program["inputs"]) != set(names) or any(len(row) != len(names) for row in alphabet):
            raise ValueError("Supply the complete input interface")
        ports = (tuple(program["inputs"][n][1] for n in names),
                 tuple((n, t) for n, (_, t) in program["outputs"].items()))
        if contract is not None and contract != ports:
            raise ValueError("Mismatched input types or ordered output ports")
        contract = ports
        start, step, _ = transition(program, names)
        root = roots[label] = (label, start)
        paths[root] = ()
        queue = deque([root])
        while queue:
            key = queue.popleft()
            edges[key] = {}
            for row in alphabet:
                state, out = step(key[1], row)
                dest = (label, state)
                edges[key][row] = (out, dest)
                if dest not in paths:
                    if len(paths) >= limit:
                        raise ValueError("Exploration limit reached, no equivalence claim")
                    paths[dest] = paths[key] + (row,)
                    queue.append(dest)
    return roots, edges, paths


def refine(edges):
    """Split until every same-class pair agrees on outputs and successor classes."""
    classes = dict.fromkeys(edges, 0)
    while True:
        ids, updated = {}, {}
        for key, moves in edges.items():
            signature = tuple((row, out, classes[dest]) for row, (out, dest) in moves.items())
            updated[key] = ids.setdefault(signature, len(ids))
        if updated == classes:
            return classes
        classes = updated


def distinguish(edges, left, right):
    """Shortest separating input sequence, or None after exhausting the product."""
    queue = deque([(left, right, ())])
    seen = {(left, right)}
    while queue:
        a, b, path = queue.popleft()
        for row, (x, u) in edges[a].items():
            y, v = edges[b][row]
            if x != y:
                return path + (row,)
            if (u, v) not in seen:
                seen.add((u, v))
                queue.append((u, v, path + (row,)))
    return None
