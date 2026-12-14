"""Price a finite menu of prefix tests. Probe streams stop at first disagreement."""
import json
from itertools import product
from pathlib import Path

from .coverage import complement, schedules
from .memory import ARCHIVE, INDEX, learn, observe, reply
from .organ import compile_seed, grow

PLANS = schedules()
WRONG, PAUSE = 80, 30


def inspect(pair, limit, masked=False):
    path, prior = observe(pair)
    expected = INDEX[path]
    for tick, now in enumerate(PLANS[path][:limit], 1):
        if reply(pair, now, prior) != reply(expected, now, prior):
            return tick
        prior = now
    if limit == 12 and not masked and (pair[0] ^ expected[0]) & 1:
        return 12
    return 0


def school():
    faults = {complement(p) for p in ARCHIVE}
    for left, right in ARCHIVE:
        for i in range(8):
            faults.update([(left ^ (1 << i), right), (left, right ^ (1 << i))])
    faults.difference_update(ARCHIVE)
    # Exact balance, repeating complete normal cycles where possible.
    return list(sorted(faults)) + [ARCHIVE[i % len(ARCHIVE)] for i in range(len(faults))]


def fit(worlds):
    # The host supplies candidate streams and sums clock ticks.
    # Both joint counts and terminal decisions run in compiled genomes.
    board = grow()
    candidates = []
    for length in range(13):
        samples, ticks = [], 0
        for pair in worlds:
            hit = inspect(pair, length)
            ticks += hit or length
            samples.append((int(pair not in ARCHIVE), int(bool(hit))))
        weights = learn(samples)
        policy = board(weights, 0, WRONG, PAUSE)
        if policy["choice"] != 3:
            continue
        candidates.append((length, ticks, policy))
    immediate = board(learn([(int(p not in ARCHIVE), 0) for p in worlds]), 0, WRONG, PAUSE)
    return [(0, 0, immediate)] + candidates


def choose(menu, fee):
    seed = json.loads(Path(__file__).with_name("decision.json").read_text())
    seed["entry"] = "minimum"
    compare = compile_seed(seed)
    losses = [policy["loss"] + fee * ticks for _, ticks, policy in menu]
    winner = 0
    for i, loss in enumerate(losses[1:], 1):
        winner = compare(dict(a=losses[winner], b=loss, left=winner, right=i))["action"]
    assert winner == losses.index(min(losses))
    return menu[winner]


def action(policy, hit):
    return policy["high" if hit else "low"] if policy["choice"] == 3 else policy["choice"]


def evaluate(candidate, worlds, fee):
    length, _, policy = candidate
    loss = ticks = errors = pauses = 0
    for pair in worlds:
        hit = inspect(pair, length)
        ticks += hit or length
        decision = action(policy, hit)
        pauses += decision == 2
        errors += decision != 2 and decision != int(pair not in ARCHIVE)
    loss = fee * ticks + WRONG * errors + PAUSE * pauses
    return loss, ticks, errors, pauses


def run(fees):
    train = school()
    menu = fit(train)
    frozen = [(fee, choose(menu, fee)) for fee in fees]
    seen = set(train)
    fresh = [p for p in product(range(256), repeat=2) if p not in seen]
    assert not set(fresh).intersection(ARCHIVE)
    print("training", len(train), "distinct", len(seen), "fresh faults", len(fresh))
    # Every possible pair is tested. Hold ordinary prevalence at 50% in scoring.
    full = menu[-1]
    assert full[0] == 12
    for p in product(range(256), repeat=2):
        hit = inspect(p, 12)
        assert action(full[2], hit) == int(p not in ARCHIVE)
    twins = [complement(p) for p in ARCHIVE]
    assert all(inspect(p, 12) == 12 and not inspect(p, 12, masked=True) for p in twins)
    print("full check exact 65536/65536, masked anchor missed 16/16 twins")
    print("fee cap train_mean fresh_errors fresh_pauses normal_errors balanced_mean forced_full")
    for fee, candidate in frozen:
        length, ticks, policy = candidate
        train_loss, billed, *_ = evaluate(candidate, train, fee)
        assert billed == ticks and train_loss == policy["loss"] + ticks * fee
        fresh_loss, _, errors, pauses = evaluate(candidate, fresh, fee)
        normal_loss, _, false, _ = evaluate(candidate, ARCHIVE, fee)
        mean = (fresh_loss / len(fresh) + normal_loss / len(ARCHIVE)) / 2
        forced = (evaluate(full, fresh, fee)[0] / len(fresh)
                  + evaluate(full, ARCHIVE, fee)[0] / len(ARCHIVE)) / 2
        print(f"{fee:3} {length:3} {train_loss/len(train):10.3f} {errors:12} {pauses:12} "
              f"{false:13} {mean:13.3f} {forced:11.3f}")


if __name__ == "__main__":
    run([0, 1, 2, 4, 10, 30])
