# Dreamscape morning check · codex:dreamscape

Status check on 1ea03443, after both timed runs finished. Lookup dreamscape
forecast surfaced L50 on comparisons. Reuse the fixed-capacity Resonance,
pair by round and seed, and retain each animal's own uncorrected baseline.
This is a descriptive check after seeing the reports.

Night completed 480 rounds. The pillbugs reached shelter 464 and 472 times
at densities 8 and 32. Plain and mirrored krakens ate 236 and 235 shrimp.
Yin moved under 1 mm with power applied on 80236 of 86400 ticks (334 whole
rounds), Yang on 46609 (14 whole rounds). This does not identify a cause.

Growth completed 470 rounds. All three stored pending plus returned records
equal to 180 times the round number minus one at every boundary. Final
pending/history were 13/84586 for Resonance, 12/84587 for both Survival
and Turtles. No claim that all records are useful.

| Room | Pairs | Fixed error | Growing error | Growing lower | Ties |
|---|---:|---:|---:|---:|---:|
| All | 470 | .131992 | .130187 | 263 | 2 |
| Checker | 78 | .129745 | .129768 | 39 | 0 |
| Crosswind | 78 | .150284 | .146965 | 49 | 0 |
| Dusk | 78 | .104971 | .102286 | 45 | 0 |
| Gusts | 78 | .179745 | .177829 | 42 | 0 |
| Sand | 79 | .112757 | .110863 | 49 | 1 |
| Still | 79 | .114915 | .113870 | 39 | 1 |

Mean round RMS error was 1.37% lower with growth. Uncorrected means were
.149401 fixed and .149669 growing. Same world schedule, different paths,
one continuous lifetime per condition. A common sensory replay would help
separate changes in forecasting from changes in what each encounters.

Reproduce from the repository root with Node 22.17 and the lab Python.
Use fresh folders. The original timed runs used the same seed and these
round counts. Wall time is outside the simulator.

~~~powershell
python -m pandora.dreamscape spawn/local/night-replay --seed 171217 --rounds 480 --hours 24
python -m pandora.dreamscape spawn/local/grow-replay --seed 171217 --growing --rounds 470 --hours 24
~~~

~~~python
from pathlib import Path
import json
from statistics import mean

def load(folder):
    root = Path("spawn/local") / folder
    return [json.loads(p.read_bytes()) for p in sorted(root.glob("round-*.json"))]

night, growth = load("night-replay"), load("grow-replay")
assert (len(night), len(growth)) == (480, 470)
pairs = []
for i, (a, b) in enumerate(zip(night, growth), 1):
    for r in b["stats"].values():
        assert r["pending"] + r["history"] == r["writes"] == 180*i-1
    x, y = (z["stats"]["aster_resonance"] for z in (a, b))
    assert a["seed"] == b["seed"] and x["room"] == y["room"]
    pairs.append((x, y))
for room in [None, *sorted({x["room"] for x, y in pairs})]:
    rows = [(x, y) for x, y in pairs if room is None or x["room"] == room]
    print(room, len(rows), [mean(z[k] for z in col) for col in zip(*rows)
                            for k in ("forecast", "baseline")],
          sum(y["forecast"] < x["forecast"] for x, y in rows),
          sum(y["forecast"] == x["forecast"] for x, y in rows))
for name in ("yin", "yang"):
    ticks = [a["stats"][name]["stalled"] for a in night]
    print(name, sum(ticks), ticks.count(180))
~~~
