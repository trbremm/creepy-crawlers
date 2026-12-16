"""Cross input order and output order, then compare independent scalar readers."""
from itertools import permutations
import re
from time import perf_counter
from direct import HERE, submit, datetime
import sys

OLD = HERE / "drafts" / "20261212-164026"
WORDS = "zero one two three four".split()
ROLES = ("leading spaces", "spaces between numbers")
PAIRS = list(permutations(range(1, 4), 2))
FRESH = [(1, 4), (4, 1), (2, 4), (4, 2)]


def brief(a, b, mode):
    def spaces(n):
        return WORDS[n] + (" space" if n == 1 else " spaces")
    if mode == "fresh":
        return f"Separate adjacent digits by {spaces(b)}. Indent the row by {spaces(a)}."
    first, second = (a, b) if mode == "lead" else (b, a)
    roles = ("before the first number", "between numbers")
    if mode == "gap":
        roles = roles[::-1]
    return (f"{spaces(first).title()} {roles[0]} and {WORDS[second]} {roles[1]}. "
            "line2 is a list of digit strings.")


def instruction(route):
    if route in ("left", "inner"):
        return "Return only one integer. Give the number of " + ROLES[route == "inner"] + "."
    x, y = ROLES if route == "pair" else ROLES[::-1]
    return ("Return only two integers separated by a single space. "
            f"First the number of {x}, then the number of {y}.")


def collect(folder):
    folder.mkdir()
    for mode in ("gap", "lead", "fresh"):
        for a, b in FRESH if mode == "fresh" else PAIRS:
            for route in ("pair", "reverse", "left", "inner"):
                if mode == "lead" and route not in ("pair", "reverse"):
                    continue
                if mode == "fresh" and route == "reverse":
                    continue
                name = f"{mode}-{a}-{b}-{route}"
                start = perf_counter()
                submit(folder, name, instruction(route), brief(a, b, mode), 12)
                with (folder / "seconds.tsv").open("a") as out:
                    print(name, round(perf_counter()-start, 3), sep="\t", file=out)


def render(pair, width):
    if pair is None:
        return None
    lead, gap = pair
    return " " * lead + (" " * gap).join(map(str, range(1, width + 1)))


def decode(raw, size):
    if re.fullmatch(" ".join([r"[0-9]"] * size), raw):
        return tuple(map(int, raw.split()))


def swap(pair):
    return None if pair is None else pair[::-1]


def score(folder):
    times = dict(line.split() for line in (folder / "seconds.tsv").read_text().splitlines())
    for mode in ("lead", "gap", "fresh"):
        cases = FRESH if mode == "fresh" else PAIRS
        scores = {}
        scalar_hits = [0, 0]
        malformed = [0, 0]
        for a, b in cases:
            target = a, b

            def read(route):
                name = f"{mode}-{a}-{b}-{route}"
                prompt = (folder / (name + ".prompt")).read_text(encoding="utf-8")
                assert prompt == instruction(route) + "\n\n" + brief(a, b, mode)
                raw = (folder / (name + ".txt")).read_text(encoding="utf-8")
                return decode(raw, 1 if route in ("left", "inner") else 2)

            direct = read("pair")
            routes = {"direct": direct, "swap": swap(direct), "twice": swap(swap(direct)),
                      "cut": None}
            if mode != "fresh":
                reverse = read("reverse")
                routes.update(reverse_raw=reverse, reverse_aligned=swap(reverse))
            if mode != "lead":
                left, inner = read("left"), read("inner")
                for i, value in enumerate((left, inner)):
                    scalar_hits[i] += value == (target[i],)
                    malformed[i] += value is None
                routes["split"] = left + inner if left and inner else None
            else:
                old = (OLD / f"counts-{a}-{b}.txt").read_text(encoding="utf-8")
                routes["old"] = decode(old, 2)
            print(mode, target, routes)
            for name, pair in routes.items():
                # The observer derives digit columns independently of the join.
                ok = True
                for n in range(4, 10):
                    row = render(pair, n)
                    columns = [] if row is None else [i for i, c in enumerate(row) if c.isdigit()]
                    ok &= columns == [a + i * (b + 1) for i in range(n)]
                assert ok == (pair == target)
                scores[name] = scores.get(name, 0) + int(ok)
        print("PASS", mode, len(cases), scores)
        if mode != "lead":
            print("Leading and gap readers", scalar_hits, "malformed", malformed)
        for route in ("pair", "reverse", "left", "inner"):
            cost = sum(float(v) for k, v in times.items()
                       if k.startswith(mode + "-") and k.endswith("-" + route))
            if cost:
                print(mode, route, round(cost, 2), "seconds")


if __name__ == "__main__":
    live = len(sys.argv) == 1
    folder = HERE / "drafts" / (datetime.now().strftime("%Y%m%d-%H%M%S") if live else sys.argv[1])
    if live:
        print(folder, flush=True)
        collect(folder)
    score(folder)
