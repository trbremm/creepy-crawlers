"""Diagnostic only. Run python -B -m joint.check_rider444."""
from functools import lru_cache
import json

from .tissue_receiver import (N, MixedRunner, artifacts, blob, card_from_genome,
                              compose, genome_from_card, host)


def source(bits, route, swap=False):
    card, _ = card_from_genome(bits, rider=True)
    card.update(name="forager", source="fixed")
    assert genome_from_card(card)[0] == list(map(int, bits))
    high = {3.88: False, 5.32: True}[card["numbers"]["rider"]["fire.gain"]]
    gain = (0.84, 1.16)[high ^ swap]
    board = compose(card, eye_gain=1. if route == "native" else gain)
    if route in ("food", "hunter"):
        # Bypass the supplied gain only on the unselected organ.
        k = 1 if route == "food" else 0
        nodes = board["modules"]["forager"]["nodes"]
        port = card["needs"][k]["sensed_by"]
        for i in range(N):
            del nodes[f"{port}__gain{i}"]
            nodes[f"organ{k}"]["inputs"][f"eye{i}"] = f"@{port}{i}"
    return json.dumps(board, sort_keys=True)


@lru_cache(None)
def run(spec):
    runner = MixedRunner(artifacts.build(json.loads(spec))["payload"]["board"])
    outputs = {}
    for active in ("eye", "hunter_eye"):
        rows = outputs[active] = {"s0": [], "s1": [], "bends": []}
        for side in (3, -3):
            runner.reset()
            row = {f"{port}{i}": value if port == active else 0.
                   for port in ("eye", "hunter_eye") for i, value in enumerate(blob(side))}
            for t in range(12):
                out = runner.step({**row, **host(t)})
                for key in ("s0", "s1"):
                    rows[key].append(out[key])
                rows["bends"].extend(out[f"bend{i}"] for i in range(N))
    return outputs


if __name__ == "__main__":
    for route in ("native", "both", "food", "hunter"):
        specs = [source(f"01{i:04b}", route) for i in range(16)]
        for i, spec in enumerate(specs):
            assert spec == specs[i % 2]
            assert spec == source(f"01{i ^ 1:04b}", route, True)
        low, high = map(run, specs[:2])
        for active in low:
            counts = {}
            for key, values in low[active].items():
                delta = [abs(a-b) for a, b in zip(values, high[active][key], strict=True)]
                counts[key] = (sum(d > 0 for d in delta), max(delta))
            print(route, active, counts, flush=True)
    print("compiled", run.cache_info().misses)
