"""How many dimensions does the genome actually have?

    python genome/dims.py                 the table, per animal and over all of them
    python genome/dims.py --json PATH     write the full matrix and findings
    python genome/dims.py --word NAME     which sheet leaves one word moves

Owner, 2026-12-17: "Consider expanding the genome to be 2D", "We could align influences",
"Explore its dimensionality in general. I said 2D just to invite the extension".

A **dimension** of the genome is an independent direction in which a word can move the grown
sheet. The measurement: flip every readable word alone on every card that has it (the C4
machinery of check.py), and record *which leaves of the grown sheet changed* rather than only
whether any did. That is a 0/1 matrix, words x sheet leaves. From it:

  rank          how many independent directions the language really has (over GF(2)).
  collinear     words with exactly the same change set: one dimension with two names.
  private       leaves moved by exactly one word: a lever of its own.
  shared        leaves moved by several words: where influences already overlap. The owner's
                "align influences" is the question of whether that overlap is on purpose.
  unreachable   leaves no word moves: the real cannot_say, measured instead of hand-listed.

Nothing is trained and nothing is random; the designer is deterministic, so one run is the
result. Reuses check.py so there is one flipper, not two.
"""
import argparse
import copy
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from genome import check as C  # noqa: E402


def leaves(x, p=""):
    """Every leaf of a grown sheet as path -> value, so two sheets can be compared leaf by leaf."""
    out = {}
    if isinstance(x, dict):
        for k, v in x.items():
            out.update(leaves(v, f"{p}.{k}" if p else str(k)))
    elif isinstance(x, list):
        for i, v in enumerate(x):
            out.update(leaves(v, f"{p}[{i}]"))
    else:
        out[p] = x
    return out


def sheet_leaves(out):
    """The leaves of what the designer grew, or one leaf saying it stopped."""
    if "stopped" in out:
        return {"<stopped>": out["stopped"][:60]}
    return leaves(dict(sheet=out["sheet"], numbers=out["numbers"]))


def moved(before, after):
    """Leaf paths that changed, were added or were removed."""
    hit = set()
    for k in set(before) | set(after):
        if before.get(k, "<absent>") != after.get(k, "<absent>"):
            hit.add(k)
    return hit


def influence(all_cards=None, only=None):
    """word -> animal -> set of sheet leaves that word moves when flipped alone."""
    all_cards = all_cards or C.cards()
    base = {n: sheet_leaves(C.grow(c)) for n, c in all_cards.items()}
    stopped = {n for n, c in all_cards.items() if "stopped" in C.grow(c)}
    conform = C.REG["dialects"]["body-card"]["conform"]
    out = defaultdict(lambda: defaultdict(set))
    refused = defaultdict(list)
    for path, w in C.CARD_WORDS.items():
        if w["status"] in ("margin", "retired") or w["type"] in ("map", "block", "margin"):
            continue
        if only and not path.endswith(only):
            continue
        for name, card in all_cards.items():
            if name in stopped:
                continue
            for i, (holder, k, v) in enumerate(C.values(card, path)):
                if not C.type_ok(w["type"], v, card):
                    continue
                mutant = copy.deepcopy(card)
                h2, _, _ = C.values(mutant, path)[i]
                new = C.flip(w, v, card)
                if new is None:
                    continue
                if new is C.DELETE:
                    del h2[k]
                else:
                    h2[k] = new
                if conform and name in conform and C.form(mutant):
                    refused[path].append(name)       # the judge of form stops it before the designer
                    continue
                out[path][C.animal(name)] |= moved(base[name], sheet_leaves(C.grow(mutant)))
    return dict(out), base, dict(refused)


def gf2_rank(rows):
    """Rank over GF(2) of 0/1 rows given as sets: how many independent directions."""
    basis = []
    for r in rows:
        cur = set(r)
        for b in basis:
            piv = min(b)
            if piv in cur:
                cur ^= b
        if cur:
            basis.append(cur)
            basis.sort(key=lambda s: min(s))
    return len(basis)


def report(infl, base, scope=None):
    """One animal's numbers, or all animals together when scope is None."""
    sets = {}
    for path, per in infl.items():
        s = set()
        for animal, hit in per.items():
            if scope and animal != scope:
                continue
            s |= {f"{animal}:{leaf}" for leaf in hit}
        if s:
            sets[path] = s
    if not sets:
        return None
    touched = Counter()
    for s in sets.values():
        touched.update(s)
    reach = set(touched)
    all_leaves = set()
    for name, lv in base.items():
        a = C.animal(name)
        if scope and a != scope:
            continue
        all_leaves |= {f"{a}:{leaf}" for leaf in lv}
    nested = crossing = disjoint = equal = 0
    paths = sorted(sets)
    for i, a in enumerate(paths):
        for b in paths[i+1:]:
            x, y = sets[a], sets[b]
            if not (x & y):
                disjoint += 1
            elif x == y:
                equal += 1
            elif x <= y or y <= x:
                nested += 1
            else:
                crossing += 1
    same = defaultdict(list)
    for path, s in sets.items():
        same[frozenset(s)].append(path)
    return dict(
        scope=scope or "all",
        words=len(sets),
        silent=sum(1 for path in infl if not sets.get(path)),
        rank=gf2_rank(sets.values()),
        patterns=len(same),
        collinear=sorted([sorted(v) for v in same.values() if len(v) > 1], key=len, reverse=True),
        leaves_reached=len(reach),
        leaves_total=len(all_leaves),
        private=sum(1 for n in touched.values() if n == 1),
        shared=sum(1 for n in touched.values() if n > 1),
        unreachable=len(all_leaves - reach),
        grown_only=len(reach - all_leaves),
        per_leaf=round(sum(touched.values()) / max(1, len(reach)), 2),
        nested=nested, crossing=crossing, disjoint=disjoint, equal=equal,
        busiest=touched.most_common(8),
        widest=sorted(((len(s), p) for p, s in sets.items()), reverse=True)[:8],
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", help="write the matrix and findings here")
    ap.add_argument("--word", help="show the leaves one word moves")
    a = ap.parse_args()

    infl, base, refused = influence(only=a.word)
    animals = sorted({C.animal(n) for n in base})

    if a.word:
        for path, per in sorted(infl.items()):
            print(f"\n{path}")
            for animal, hit in sorted(per.items()):
                print(f"  {animal}: {len(hit)} leaf/leaves")
                for leaf in sorted(hit)[:20]:
                    print(f"    {leaf}")
                if len(hit) > 20:
                    print(f"    ... and {len(hit)-20} more")
        return 0

    rows = [report(infl, base, s) for s in animals] + [report(infl, base, None)]
    rows = [r for r in rows if r]
    print(f"{'scope':12} {'words':>6} {'rank':>5} {'axes':>5} {'reached':>8} {'unreach':>8} "
          f"{'private':>8} {'shared':>7} {'cross':>6} {'nested':>7}")
    for r in rows:
        print(f"{r['scope']:12} {r['words']:6} {r['rank']:5} {r['patterns']:5} "
              f"{r['leaves_reached']:8} {r['unreachable']:8} {r['private']:8} {r['shared']:7} "
              f"{r['crossing']:6} {r['nested']:7}")
    allr = rows[-1]
    print(f"\n{allr['words']} readable words move the sheet; "
          f"{allr['rank']} independent directions over GF(2), {allr['patterns']} distinct change sets.")
    pct = 100.0 * allr["private"] / max(1, allr["leaves_reached"])
    print(f"{allr['private']} of {allr['leaves_reached']} reached leaves are private to one word ({pct:.0f}%); "
          f"{allr['shared']} are shared.")
    print(f"{allr['unreachable']} of {allr['leaves_total']} leaves of the grown sheets no word moves at all; "
          f"{allr['grown_only']} leaves exist only in a flipped sheet (a word that grows a line).")
    print(f"a reached leaf is moved by {allr['per_leaf']} words on average.")
    pairs = allr['nested'] + allr['crossing'] + allr['disjoint'] + allr['equal']
    print(f"\nof {pairs} word pairs: {allr['disjoint']} touch nothing in common, "
          f"{allr['nested']} are nested (one inside the other), {allr['equal']} are equal, "
          f"{allr['crossing']} cross (overlap, neither inside the other).")
    if allr["collinear"]:
        print("\nwords that move exactly the same leaves (one dimension, several names):")
        for g in allr["collinear"]:
            print("  " + " = ".join(g))
    print("\nwidest influence (leaves moved):")
    for n, p in allr["widest"]:
        print(f"  {n:5} {p}")
    print("\nbusiest leaves (words that move them):")
    for leaf, n in allr["busiest"]:
        print(f"  {n:5} {leaf}")
    if refused:
        print(f"\n{len(refused)} word(s) had a flip refused by the judge of form before the designer saw it.")

    if a.json:
        Path(a.json).write_text(json.dumps(dict(
            note=__doc__.split("\n")[0],
            per_scope=rows,
            matrix={p: {an: sorted(h) for an, h in per.items()} for p, per in infl.items()},
        ), indent=1, sort_keys=True), encoding="utf-8")
        print(f"\nwrote {a.json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
