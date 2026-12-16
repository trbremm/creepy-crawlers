"""Discover a small vertex, then challenge it one tick further from reset."""
import argparse
import json
from pathlib import Path
from itertools import product

from .diagrams import FieldRunner, compile_board, parse
from .history import errors, export_table, load_table, minimum, separators, suffix_memory
from .substitution import decide

LEVELS = (0., -.25, .25, -.3125, .3125, -.625, .625)
READERS = {"signed": decide, "active": lambda x: abs(decide(x)),
           "positive": lambda x: int(decide(x) > 0)}


def relay():
    return FieldRunner(compile_board(parse("relay\npart one x\nx -> R -> y\ny => out")))


def layer(runner, levels, depth):
    for word in product(levels, repeat=depth):
        runner.reset()
        for x in word:
            y = runner.step({"x": x})["out"]
        yield word, y


def study(levels, depth, readers):
    runner = relay()
    frozen, raw, rows = {}, {}, []
    for h in range(1, depth+1):
        fresh = dict(layer(runner, levels, h))
        raw.update(fresh)
        for name, read in readers.items():
            samples = {w: read(y) for w, y in raw.items()}
            misses = None
            if name in frozen:
                previous = frozen[name]
                challenge = {w: samples[w] for w in fresh}
                failures = [list(errors(v, challenge)) for v in (previous.first, previous.last)]
                misses = [len(f) for f in failures]
                print(" ", name, "fresh errors first/last", *(len(f) for f in failures),
                      "/", len(fresh), "first miss", failures[0][:1])
            m = minimum(levels, samples)
            for v in (m.first, m.last):
                if next(errors(v, samples), None) is not None:
                    raise AssertionError("Construction failed on a known word")
            pairs = sum(1 for _ in separators(levels, samples, m.representatives))
            rows.append(dict(depth=h, reader=name, slots=m.slots, states=len(m.representatives),
                             pairs=pairs, previous_misses=misses, words=len(fresh)))
            frozen[name] = m
            print(h, name, "slots", m.slots, "states", len(m.representatives),
                  "bits", (len(m.representatives)-1).bit_length(), flush=True)
            if m.conflict and name == "signed":
                slots, pair = suffix_memory({w: samples[w] for w in fresh})
                print("  fixed age slots", slots, "conflict",
                      [(w, raw[w], samples[w]) for w in (pair or ())])
                rows[-1].update(same_age_slots=slots,
                                example=[(w, raw[w], samples[w]) for w in (pair or ())])
    tables = {name: export_table(m) for name, m in frozen.items()}
    for name, table in tables.items():
        restored = load_table(json.loads(json.dumps(table)))
        if any(restored.run(w)[-1] != readers[name](y) for w, y in raw.items()):
            raise AssertionError("Export did not preserve the observed answers")
    return dict(checkpoint="relay_avg_s3", density=1, threshold=.3, horizon=depth,
                results=rows, tables=tables)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--depth", type=int, default=4)
    parser.add_argument("--binary", action="store_true", help="compare two sign alphabets")
    parser.add_argument("--save", type=Path, help="write results and final transition tables")
    args = parser.parse_args()
    if args.depth < 1:
        parser.error("depth must be positive")
    reports = {}
    if args.binary:
        for amp in (.3125, .625):
            print("magnitude", amp)
            reports[str(amp)] = study((-amp, amp), args.depth, {"signed": decide})
    else:
        reports["seven"] = study(LEVELS, args.depth, READERS)
    if args.save:
        args.save.write_text(json.dumps(reports, indent=2) + "\n", encoding="utf-8")
