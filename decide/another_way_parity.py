"""Generate a fixed sequence for Python/JavaScript reaction parity."""
import json
from another_way_live import ROOT, Reaction

rows = {}
for seed in (1, 2):
    reaction = Reaction(seed)
    rows[seed] = [reaction.step(1 - .007 * min(t, 12) + .002 * max(t - 24, 0), .01, 0. if 35 <= t < 40 else 1.)
                  for t in range(60)]
path = ROOT / 'decide/results/another_way_parity_20261211.json'
with path.open('x', encoding='utf-8') as f: json.dump(rows, f)
