"""Check the frozen organ twice, holding its selected line fixed."""
from pathlib import Path
import json
import sys
import turn as t
import organ as o
from organ_focus import read_middle

ROOT = o.HOME / "doubt1"
GROUPS = [tuple(s.split("/")) for s in (
    "copper/silk/wood peach/plum/grape bell/horn/drum pebble/dune/moss "
    "sparrow/otter/ant black/white/pink frobin/velka/nuzim orbit/quartz/pollen "
    "bud/bud_end/stem_end port/port_in/port_out value_a/value_b/value_c "
    "hill/hilltop/top tile/tile_1/tile_2 right_arm/left_arm/arm "
    "code/codeword/word pin/pine/pinecone").split()]
FROZEN = json.loads((t.ROOT / "frozen.json").read_text())
assert FROZEN["reader"] == t.TREE
HEADS = FROZEN["heads"]

def inspect_line(prompt, index, score):
    """Two signed distances and a warning. No label input."""
    center = t.rotate(prompt, index)
    a, b, c, q = center.splitlines(True)
    margins = []
    for view in (center, c+b+a+q):
        used = []
        def measure(p):
            used.append(score(p))
            return used[-1]
        answer = read_middle(view, measure, t.TREE)
        margin = used[1] - used[0] - t.TREE[1]
        assert answer == int(margin >= 0)
        margins.append(margin)
    u, v = margins
    return u, v, (u >= 0) != (v >= 0)


def inspect(prompt, bank, score, shift=0):
    index = (t.aim(bank[t.mask(prompt)], HEADS) + shift) % 3
    return index, inspect_line(prompt, index, score)


def pairs(groups, scores):
    for group in groups:
        for i, name in enumerate(group):
            for bit in (0, 1):
                bits = [0]*3
                bits[i] = bit
                p = o.scene(group, bits, i)
                yield group, name, bit, *inspect_line(p, i, scores.__getitem__)


def matched(margins, n):
    if not n:
        return [0.0]*len(margins)
    cutoff = sorted(margins)[n-1]
    weight = (n - sum(x < cutoff for x in margins))/margins.count(cutoff)
    return [weight if x == cutoff else float(x < cutoff) for x in margins]


def summary(rows, reverse=False, verbose=False):
    first = [r[4 if reverse else 3] for r in rows]
    wrong = [(v >= 0) != r[2] for v,r in zip(first, rows)]
    flags = [r[-1] for r in rows]
    reject = matched(list(map(abs, first)), sum(flags))
    caught = sum(w and f for w,f in zip(wrong, flags))
    cheap = sum(w*r for w,r in zip(wrong, reject))
    print("reverse" if reverse else "forward", "N", len(rows), "errors", sum(wrong),
          "flags", sum(flags), "caught", caught, "silent", sum(wrong)-caught,
          "margin caught", cheap, "margin retained errors", sum(wrong)-cheap)
    for desc, mask in [("flags", flags), ("silent", [w and not f for w,f in zip(wrong,flags)]),
                       ("errors", wrong)]:
        print(desc, "triples", len({r[0] for r,m in zip(rows,mask) if m}))
    if verbose:
        for r,w,m in zip(rows,wrong,reject):
            if w or r[-1] or m:
                print("/".join(r[0]), r[1], r[2], round(r[3],5), round(r[4],5),
                      "wrong", w, "warn", r[-1], "margin reject", m)
    return sum(wrong), sum(flags), caught, cheap


def full(bank, scores, shift):
    aim_errors = errors = flags = caught = silent_aim = 0
    for g in GROUPS:
        for perm in t.ORDERS:
            names = tuple(g[i] for i in perm)
            for i in range(3):
                for bits in o.CUBE:
                    p = o.scene(names, bits, i)
                    j, (u,v,flag) = inspect(p, bank, scores.__getitem__, shift)
                    wrong = (u >= 0) != bits[i]
                    aim_errors += j != i
                    errors += wrong
                    flags += flag
                    caught += wrong and flag
                    silent_aim += j != i and wrong and not flag
    print("shift", shift, "missed cues", aim_errors//8, "errors", errors, "warn", flags,
          "caught", caught, "silent", errors-caught, "silent off-target", silent_aim)
    return aim_errors//8, errors, flags, caught


def replay(root):
    bank, scores, _ = t.load(root, "fresh", GROUPS)
    rows = list(pairs(GROUPS, scores))
    summary(rows, verbose=True)
    summary(rows, True)
    for subset in (rows[:48], rows[48:]):
        summary(subset)
    for shift in (0,1):
        full(bank, scores, shift)


def trace(names, bits, question):
    bank, scores, _ = t.load(ROOT, "fresh", GROUPS)
    if len(bits) != 3 or set(bits)-set("01") or question not in names:
        raise ValueError("Supply three bits and ask about one of the three names")
    prompt = o.scene(names, bits, names.index(question))
    if t.mask(prompt) not in bank:
        raise ValueError("Choose one of the recorded triples, in any order")
    j, (u,v,warning) = inspect(prompt, bank, scores.__getitem__)
    print(prompt, "selected", names[j])
    for k,m in zip((-1,1),(u,v)):
        print(names[(j+k)%3], names[j], names[(j-k)%3],
              "margin", round(m,5), "answer", int(m>=0))
    print("disagreement", warning, "expected", bits[names.index(question)])


if __name__ == "__main__":
    if sys.argv[1:2] == ["collect"]:
        t.collect(Path(sys.argv[2]) if len(sys.argv)>2 else ROOT, fresh_only=GROUPS)
    elif sys.argv[1:2] == ["trace"]:
        trace(tuple(sys.argv[2:5]), sys.argv[5], sys.argv[6])
    else:
        replay(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT)
