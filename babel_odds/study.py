"""Run python -m babel_odds.study with Node 22+ from the project root."""
from fractions import Fraction
from itertools import product
import json

from babel_price.study import MISS, PAIR, gate_table, plan, replay

FEE = 1
DOORS = {n: (0,) * (10 - n) + (1,) * n for n in (4, 5, 6)}
KEYS = ("purchases", "misses", "loss")


def score(policy, future):
    return replay(product(PAIR, DOORS[future]), {1: policy}, FEE)["gate"]


def run():
    gate = gate_table()
    control = plan(1, (0, 0, 1, 1, 1), FEE, gate)
    waiting = (*control[:2], 0)
    first = {"paid": score(control, 5), "wait": score(waiting, 5)}
    assert first["paid"]["loss"] - first["wait"]["loss"] == 20
    assert score(control, 6)["loss"] < score(waiting, 6)["loss"]
    histories = list(product((0, 1), repeat=5))
    learned = {h: plan(1, h, FEE, gate) for h in histories}
    for h in histories:
        assert learned[h] == learned[tuple(sorted(h))]
    evidence = {"00111_fair_20": first, "policy_by_ones": {
        sum(h): learned[h] for h in histories}}
    evidence["loss_by_ones"] = {
        n: {future: Fraction(score(policy, future)["loss"], 20) for future in DOORS}
        for n, policy in evidence["policy_by_ones"].items()
    }
    for prior, future in product((5, 6), DOORS):
        oracle = plan(1, DOORS[future], FEE, gate)
        rows = {}
        mass = 0
        for h, empirical in learned.items():
            n = sum(h)
            weight = Fraction(prior**n * (10-prior)**(5-n), 10**5)
            mass += weight
            choices = {
                "mirror": (PAIR[0], oracle[1], 0),
                "oracle": oracle,
                "oracle_wait": (*oracle[:2], 0),
                "oracle_ask": (*oracle[:2], 1),
                "buy_only_estimated": (*oracle[:2], empirical[2]),
                "empirical": empirical,
                "empirical_wait": (*empirical[:2], 0),
                "empirical_ask": (*empirical[:2], 1),
            }
            for name, policy in choices.items():
                values = score(policy, future)
                row = rows.setdefault(name, dict.fromkeys(KEYS, 0))
                for k in KEYS:
                    row[k] += weight * values[k] / 20
        assert mass == 1
        for row in rows.values():
            assert row["loss"] == row["misses"] * MISS + row["purchases"] * FEE
            assert row["loss"] >= rows["oracle"]["loss"]
        evidence[f"{prior}_to_{future}"] = rows
    return evidence


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions for the replay")
    print(json.dumps(run(), default=float, indent=2))
