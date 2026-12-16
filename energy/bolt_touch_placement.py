"""Move a conditioning history between two BOLT capacitors before a fixed paired probe."""
import json
import math
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import torch

from bend_budget import bend, budget

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from volumes.engine import execute

RESULTS = ROOT / "docs/energy/results"


def probe_grant(descriptor, history):
    currents = {}
    for tick, demand in enumerate([*history, 1]):
        currents[str(2*tick)] = "1/20"
        currents[str(2*tick+1)] = str(-Fraction(str(demand)))
    descriptor["cases"] = [dict(name="probe", ticks=len(currents),
                                parameters=dict(initial_charge=2, capacity=2, retain=1),
                                inputs=dict(current=dict(at=currents, default=0), drain=dict(default=False)))]
    run = execute(descriptor)["runs"][0]
    port = list(run["program"]["outputs"]).index("charge")
    before, after = run["trace"][-2:]
    return float(Fraction(before[port]) - Fraction(after[port]))


@torch.no_grad()
def commands(seed, grants):
    skin = budget.drum.load(seed)
    n = len(budget.drum.K.cells(budget.SPACING)[0])
    pressure = torch.zeros(1, n, 8)
    pressure[0, [24, 48], :4] = math.log1p(5)
    q, direction = skin.qs(pressure)
    sources = q.repeat(len(grants)+1, 1)
    sources[:-1, [24, 48]] *= torch.tensor(grants)
    sources[-1] = 0
    fields = skin.field(sources, direction, budget.SPACING)
    segments = budget.drum.K.to_segments(fields.numpy(), budget.SPACING, 16)
    port = torch.from_numpy(bend.ring_of(segments))
    net = bend.Net()
    net.load_state_dict(torch.load(Path(bend.HERE)/"runs"/f"tfield_bend_{seed}_es_2_best.pt", weights_only=True))
    own = torch.zeros(len(port), 16, 6)
    up = down = torch.zeros(len(port), 16, bend.M)
    size = torch.full_like(own[..., :1], budget.drum.tt.LENGTH/16/.2)
    for tick in range(20):
        a, up, down = net.step(own, torch.zeros_like(port) if tick < 8 else port, size, up, down)
    cmd = a[:, [6, 12], 0] - a[:, [6, 12], 1]
    return (cmd[:-1] - cmd[-1]).tolist()


def main():
    descriptor = json.loads(subprocess.check_output(
        ["git", "show", "ec340eed:volumes/examples/capacitor.json"], cwd=ROOT))
    descriptor["entry"] = "capacitor"
    archive = json.loads((RESULTS/"relay_local_20261211.json").read_text())
    selected = json.loads((RESULTS/"relay_disagreement_20261211.json").read_text())
    rows = []
    for case in selected:
        seed, name = case["seed"], case["history"]
        history = archive["histories"][name]
        used = probe_grant(descriptor, history)
        fresh = probe_grant(descriptor, [0]*len(history))
        assert abs(used-case["reference_source"]) < 1e-6 and fresh == 1
        left, right = commands(seed, [[used, fresh], [fresh, used]])
        trial = next(t for t in archive["trials"] if t["seed"] == seed)
        reference = next(r for r in trial["touch"]["full_lookup"] if r["history"] == name and r["arm"] == "scaffold")
        assert max(abs(x-y) for x,y in zip(left,reference["command"])) < 1e-5
        rows.append(dict(seed=seed, history=name, conditioned_grant=used, fresh_grant=fresh,
                         conditioned_24=left, conditioned_48=right, delta=[y-x for x,y in zip(left,right)]))
    destination = RESULTS/"bolt_touch_placement_20261211.json"
    destination.write_text(json.dumps(rows, indent=2, allow_nan=False)+"\n")
    for row in rows:
        print(row)


if __name__ == "__main__":
    torch.set_num_threads(1)
    main()
