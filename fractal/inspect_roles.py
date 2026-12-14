"""Fractal. Find repeated actions and try exchanging their dependencies offline."""
from collections import defaultdict
from itertools import permutations
from pathlib import Path

from agent_shelf.compose import ROOT, compose

# Human interpretations. Each source must still contain the cited duty.
DUTIES = {
    "SANDBOX_MANAGER.md": {
        "aim": "Keep the question verbatim",
        "check": "trace the output to the component",
        "report": "what failed and how to replay",
    },
    "REVIEWER.md": {
        "notice": "start with the moment worth seeing",
        "check": "Identify the code or part that supplies",
        "report": "offer the narrower sentence",
    },
    "SPECIALIST_COORDINATOR.md": {
        "aim": "Keep the question intact",
        "curiosity_review": "Exchange the strongest objections",
        "report": "narrowest supported claim",
    },
}


def render(rows):
    return "\n".join(" ".join(row) for row in rows)


def ancestors(rows, end):
    needed = {end}
    selected = []
    for row in reversed(rows):
        if row[0] in needed:
            selected.append(row)
            needed.update(row[2:])
    return selected[::-1]


def read_board(path):
    source = path.read_text(encoding="utf-8")
    compose(source)
    rows = [s.split() for s in source.splitlines() if s.strip() and not s.lstrip().startswith("#")]
    return ancestors(rows, rows[-1][0])


def inspect(rows):
    # Keep both the local operation and the full history of each ordered input.
    types = {"request": "Request", "record": "Record"}
    history = {key: key for key in types}
    for out, op, *inputs in rows:
        part = (ROOT / "parts" / (op + ".md")).read_text(encoding="utf-8")
        types[out] = part.splitlines()[0].split(" -> ")[1]
        history[out] = (op, tuple(history[i] for i in inputs))
        yield out, op, types[out], history[out]


def splice(target, wire, donor, end):
    # Replace the entire producer path. Retain the receiving wire and consumer.
    prefix = "borrowed_"
    while any(row[0].startswith(prefix) for row in target):
        prefix += "_"
    path = ancestors(donor, end)
    names = {row[0]: prefix + row[0] for row in path}
    names[end] = wire
    before = target[:next(i for i, row in enumerate(target) if row[0] == wire)]
    available = {h: out for out, op, _, h in inspect(before) if op in {"aim", "notice"}}
    graft = []
    for (out, op, *inputs), (_, _, _, history) in zip(path, inspect(path)):
        if out != end and history in available:
            names[out] = available[history]
        else:
            graft.append([names[out], op, *(names.get(i, i) for i in inputs)])
    rows = [step for row in target for step in (graft if row[0] == wire else [row])]
    return ancestors(rows, rows[-1][0])


def main():
    boards = {p.stem: read_board(p) for p in sorted(ROOT.glob("*.board"))}
    roles = defaultdict(list)
    for guide, duties in DUTIES.items():
        source = (ROOT.parent / guide).read_text(encoding="utf-8")
        for op, quote in duties.items():
            if quote not in source:
                raise ValueError(f"Revisit {guide} mapping for {op}")
            roles[op].append(Path(guide).stem)
    uses = defaultdict(dict)
    findings = []
    for name, rows in boards.items():
        for out, op, kind, history in inspect(rows):
            uses[op][name] = history
            if kind == "Finding":
                findings.append((name, out, op))
    for op, runs in sorted(uses.items()):
        if len(runs) > 1 or roles[op]:
            print(f"{op} | {', '.join(roles[op])} | {', '.join(runs)} | "
                  f"{len(set(runs.values()))} distinct input histories")
    for (a, wire, old), (b, end, new) in permutations(findings, 2):
        if old == new:
            continue
        direct = [[out, new if out == wire else op, *args]
                  for out, op, *args in boards[a]]
        print(f"{b} -> {a}")
        try:
            compose(render(direct))
        except ValueError as exc:
            if not str(exc).startswith(new + " expects "):
                raise
            print("  single action rejected:", exc)
        else:
            print("  single action accepted")
        full = splice(boards[a], wire, boards[b], end)
        compose(render(full))
        print("  whole path accepted:", " ".join(row[1] for row in full))


if __name__ == "__main__":
    main()
