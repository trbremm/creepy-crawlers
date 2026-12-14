"""Challenge the language repair on frozen relay histories."""
import json
from .history import minimum, errors, separators
from .relay_history import relay, layer, decide
from .history_repair import repair


def challenge(amp):
    levels = (-amp, amp)
    runner = relay()
    train = {w: decide(y) for d in range(1, 11) for w, y in layer(runner, levels, d)}
    fit = minimum(levels, train)
    queries = {}

    def read(w):
        runner.reset()
        for x in w:
            y = runner.step({"x": x})["out"]
        queries[w] = decide(y)
        return queries[w]

    candidates = [fit.first, fit.last]
    report = {}
    try:
        patched, _ = repair(levels, train, read)
        candidates.append(patched)
    except ValueError as exc:
        report["unresolved"] = exc.args[0]
    layer11 = {w: decide(y) for w, y in layer(runner, levels, 11)}
    test = {w: y for w, y in layer11.items() if w not in queries}
    full = train | layer11
    reps = minimum(levels, full).representatives
    report["states11"] = len(reps)
    report["separated"] = sum(1 for _ in separators(levels, full, reps))
    report["queries"] = [("".join("+" if x > 0 else "-" for x in w), y)
                         for w, y in queries.items()]
    for v in candidates:
        failures = list(errors(v, test))
        report[v.label] = dict(query_errors=len(list(errors(v, queries))),
                               train_errors=sum(1 for _ in errors(v, train)),
                               misses=len(failures), first=failures[:1])
    return dict(amp=amp, extra=len(queries), test=len(test), result=report)


if __name__ == "__main__":
    print(json.dumps([challenge(a) for a in (.3125, .625)], indent=2))
