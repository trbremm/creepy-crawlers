"""Offline diagnostic for #444. No registry, compiler or controller changes."""
import json
from functools import lru_cache

from volumes import artifacts
from volumes.clash import host
from volumes.mixed_board import MixedRunner
from .board import N, blob, compose
from .translate import TISSUE, card_from_genome, genome_from_card


@lru_cache(None)
def run(source):
    """Build once per byte-identical descriptor. Reset at each side."""
    board = artifacts.build(json.loads(source))["payload"]["board"]
    runner = MixedRunner(board)
    heads, bends = [], []
    for side in (3, -3):
        runner.reset()
        row = {f"eye{i}": value for i, value in enumerate(blob(side))}
        row.update({f"hunter_eye{i}": 0. for i in range(N)})
        for t in range(12):
            out = runner.step({**row, **host(t)})
            heads.append(out["s0"])
            bends.extend(out[f"bend{i}"] for i in range(N))
    return json.dumps(board, sort_keys=True), tuple(heads), tuple(bends)


def trace(code, arm):
    card, _ = card_from_genome(code, rider=arm != "plain")
    card.update(name="forager", source="fixed")
    recovered, _ = genome_from_card(card)
    gain = 1.
    if arm in ("read", "swap"):
        # Supplied two-level adapter, not a physical conversion of tissue units.
        high = {3.88: False, 5.32: True}[card["numbers"]["rider"]["fire.gain"]]
        gain = (0.84, 1.16)[high ^ (arm == "swap")]
    source = json.dumps(compose(card, eye_gain=gain))
    board, head, bends = run(source)
    return dict(card=json.dumps(card), recovered=tuple(recovered), source=source,
                board=board, head=head, bends=bends)


def main():
    arms = {}
    for arm in ("plain", "rider", "read", "swap"):
        rows = arms[arm] = [trace(f"01{i:04b}", arm) for i in range(16)]
        keys = rows[0].keys()
        changed = {}
        for j, (field, _, _) in enumerate(TISSUE):
            mask = 8 >> j
            changed[field] = {k: sum(rows[i][k] != rows[i | mask][k]
                                     for i in range(16) if not i & mask) for k in keys}
        print(json.dumps(dict(arm=arm, distinct={k: len({r[k] for r in rows}) for k in keys},
                              changed=changed)))
    for i, row in enumerate(arms["rider"]):
        assert row["recovered"] == tuple(map(int, f"01{i:04b}"))
        assert row["source"] == arms["plain"][i]["source"]
        assert arms["read"][i]["board"] == arms["swap"][i ^ 1]["board"]
    low, high = arms["read"][:2]
    for key in ("head", "bends"):
        differences = [abs(a-b) for a, b in zip(low[key], high[key])]
        print(key, "changed", sum(d > 0 for d in differences), "of", len(differences),
              "max", max(differences), "first", next((i for i,d in enumerate(differences) if d), None))
    for arm in ("rider", "read", "swap"):
        print(arm, "tick 12 by setting and side", [r["head"][11::12] for r in arms[arm][:2]])
    print("distinct descriptors compiled", run.cache_info().misses)


if __name__ == "__main__":
    main()
