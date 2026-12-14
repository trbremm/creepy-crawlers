"""Run python -m graft_search.study. Python 3.11+ and Node 22."""
from collections import Counter
from itertools import permutations, product
import json
from pathlib import Path
import subprocess

from babel_listener.community import graft
from babel_listener.listen import FILE, compile_block
from basis.language import run
from colony.study import HERE, compile_tree

PINS = "xyzwv"  # pulse, reply, every, some, bought
ROWS = list(product(range(2), repeat=5))
SOURCE = json.loads((HERE / "community.json").read_text())


def observe(tree):
    p = compile_tree(tree, PINS)
    return dict(zip(ROWS, run(p, ROWS), strict=True)), len(p["steps"])


def candidates():
    for order, outer, inner in product(permutations(PINS), (False, True), "-xyz"):
        pins = dict(zip("xyz", order[:3]))
        if inner != "-":
            pins[inner] = ["0001", order[4], pins[inner]]
        tree = graft(SOURCE, pins)
        if outer:
            tree = ["0001", order[3], tree]
        yield dict(order="".join(order), output_gate=outer, input_gate=inner, tree=tree)


def schedule():
    dna = json.loads(FILE.read_text())
    authorize, _ = compile_block(dna["before"], dna["gates"])
    native, _ = compile_block(dna["after"], dna["gates"])

    def judge(row):
        x, y, z, w, v = row
        return native((v, w, z, y, x))[0]

    examples = []
    for history, sender, door in product(ROWS, ((1, 0), (1, 1)), (0, 1)):
        buy, low, high = authorize(history)
        reply = sender[1] if buy else None
        pulse = sender[door]
        examples.append(tuple((pulse, pad if reply is None else reply, high, low, buy)
                              for pad in (0, 1)))
    return examples, judge


def ask(fits, flags):
    # The question selector sees candidate tables only. A four-row block has
    # a fixed authorization and no purchase, so both placeholder values are legal.
    blocks = [[(x, y, *f) for x, y in product(range(2), repeat=2)] for f in flags]
    rules = [["".join(str(table[r]) for r in block) for _, table in fits] for block in blocks]
    js = """
    import {histories, separate} from './docs/dreamwalker/mind.js'
    const blocks = JSON.parse(process.argv[1])
    console.log(JSON.stringify(blocks.map(b => histories.indexOf(separate(b)))))
    """
    indexes = json.loads(subprocess.check_output(
        ["node", "--input-type=module", "-e", js, json.dumps(rules)]))
    return next((block[i] for block, i in zip(blocks, indexes) if i >= 0), None)


def study():
    examples, judge = schedule()
    zero, one = zip(*examples)
    labels = {row: judge(row) for row in zero}
    bare, _ = observe(SOURCE)
    assert sum(bare[r] != labels[r] for r in zero) == 1
    fits, n, work = [], 0, 0
    for record in candidates():
        table, steps = observe(record["tree"])
        n += 1
        work += steps * len(ROWS)
        if all(table[row] == bit for row, bit in labels.items()):
            fits.append((dict(record, steps=steps), table))
    assert n == 960 and fits
    flags = sorted({r[2:] for r in zero if not r[4]})
    witness = ask(fits, flags)
    assert witness in one and witness not in labels
    answer = judge(witness)

    def filter_at(row):
        return [(record, table) for record, table in fits if table[row] == judge(row)]

    before = filter_at((witness[0], 0, *witness[2:]))
    after = filter_at(witness)
    assert before == fits and 0 < len(after) < len(fits)
    assert all(judge(a) == judge(b) for a, b in examples)
    reference = {row: judge(row) for row in ROWS}
    trace = []
    for record, table in fits:
        errs = sum(table[r] != reference[r] for r in one)
        full = sum(table[r] != reference[r] for r in ROWS)
        swapped = sum(table[(x, z, y, w, v)] != reference[x, y, z, w, v] for x, y, z, w, v in zero)
        trace.append(dict(record, answer=table[witness], pad_one_errors=errs,
                          full_errors=full, swap_reply_every_errors=swapped))
    expected = Counter({(16, 0, 60, 10, 1): 2, (20, 1, 0, 8, 3): 4})
    assert Counter((r["steps"], r["answer"], r["pad_one_errors"], r["full_errors"],
                    r["swap_reply_every_errors"]) for r in trace) == expected
    assert len({tuple(table.values()) for _, table in fits}) == 2
    assert len({tuple(table.values()) for _, table in after}) == 1
    assert witness == (0, 1, 0, 1, 0) and answer == 1
    assert len(labels) == 9 and len(zero) == 128
    return dict(attempts=n, scheduled=len(zero), distinct=len(labels),
                compiled_steps_evaluated=work, before=len(fits), restored=len(after),
                flags=flags, question=witness, answer=answer,
                unresolved=ask(after, flags), fits=trace)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    evidence = json.dumps(study(), indent=2)
    assert json.loads(evidence) == json.loads(Path(__file__).with_name("results.json").read_text())
    print(evidence)
