"""Offline development budgets for a small shelf of instruction boards."""
import argparse
import json
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory

from fractal.inspect_roles import ROOT, compose, read_board

BASE = frozenset({"aim", "notice"})


@dataclass(frozen=True)
class Need:
    member: str
    requires: frozenset[str]
    priority: int = 1


def collect():
    return [Need(p.stem, frozenset(row[1] for row in read_board(p)))
            for p in sorted(ROOT.glob("*.board"))]


def pool(tree):
    """Repeated copies of one request have one voice, however deeply nested."""
    if isinstance(tree, Need):
        return {tree.member: tree}
    result = {}
    for branch in tree:
        for key, need in pool(branch).items():
            if result.setdefault(key, need) != need:
                raise ValueError(f"Conflicting reports for {key}")
    return result


def decide(tree, budget, prices, owned=BASE, allowed=None):
    if type(budget) is not int or budget < 0:
        raise ValueError("Budget must be a nonnegative integer")
    requests = pool(tree)
    missing = {k: v.requires - owned for k, v in requests.items() if v.requires - owned}
    parts = sorted(set().union(*missing.values()))
    if any(type(prices[p]) is not int or prices[p] <= 0 for p in parts):
        raise ValueError("Expected positive integer prices")
    if any(type(n.priority) is not int or n.priority <= 0 for n in requests.values()):
        raise ValueError("Expected positive integer priorities")
    # With positive prices an optimum only needs the union of completed requests.
    offers = {frozenset()}
    for bundle in missing.values():
        if allowed is None or bundle <= allowed:
            offers |= {plan | bundle for plan in offers}

    def rank(plan):
        done = [k for k, gap in missing.items() if gap <= plan]
        return (-sum(requests[k].priority for k in done), -len(done),
                sum(prices[p] for p in plan), sorted(plan))

    plan = min((s for s in offers if sum(prices[p] for p in s) <= budget), key=rank)
    return dict(buy=sorted(plan), left=budget-rank(plan)[2],
                served=sorted(k for k, gap in missing.items() if gap <= plan),
                waiting={k: sorted(gap-plan) for k, gap in sorted(missing.items()) if gap-plan},
                demand={p: sorted(k for k, gap in missing.items() if p in gap) for p in parts})


def verify(owned, members):
    """Install each part once and try the actual receiving compiler."""
    with TemporaryDirectory() as folder:
        shelf = Path(folder)
        for part in owned:
            name = part + ".md"
            (shelf / name).write_bytes((ROOT / "parts" / name).read_bytes())
        ready = []
        for key in members:
            try:
                compose((ROOT / (key + ".board")).read_text(encoding="utf-8"), shelf)
            except FileNotFoundError as err:
                if Path(err.filename).parent != shelf:
                    raise
            else:
                ready.append(key)
        return sorted(ready)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("budget", type=int, nargs="+", help="credits per round, leftovers carry")
    parser.add_argument("--urgent", choices=[n.member for n in collect()])
    parser.add_argument("--double", choices=sorted(set().union(*(n.requires for n in collect())) - BASE))
    args = parser.parse_args()
    needs = [Need(n.member, n.requires, 4 if n.member == args.urgent else 1) for n in collect()]
    prices = {p: 1 + (p == args.double) for n in needs for p in n.requires - BASE}
    groups = [needs[::2], needs[1::2]]
    owned, balance = BASE, 0
    for grant in args.budget:
        if grant < 0:
            parser.error("Grants must be nonnegative")
        balance += grant
        local = {','.join(n.member for n in g): decide(g, balance, prices, owned)['buy']
                 for g in groups}
        choice = decide(groups, balance, prices, owned)
        owned = owned.union(choice['buy'])
        balance = choice['left']
        ready = verify(owned, pool(groups))
        if set(ready) != set(pool(groups)) - set(choice['waiting']):
            raise RuntimeError("Shelf disagrees with funded plan")
        print(json.dumps(dict(credits=grant, proposals=local, **choice, compiled=ready), indent=2))


if __name__ == "__main__":
    main()
