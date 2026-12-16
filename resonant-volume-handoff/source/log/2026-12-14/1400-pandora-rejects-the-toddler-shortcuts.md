> Local edition, 15 December 2026. Outside paths are plain citations. Administrative footer omitted where applicable.

## 2026-12-14 14:00 — Pandora rejects the toddler shortcuts


Question recorded before testing as SPAWN pandora-creature-path.
Could a visibly moving toddler pass a supplier check after bypassing the
lab? A reminder might improve the plan. A live intervention could catch a
decorative supplier even if the plan sounded right. Chose the latter with
persistent agent instructions (original reference `../../AGENTS.md`) and a [workflow](../../pandora/CREATURES.md).

Three regression cases stay available for comparison. The walking
controller (original reference `../../biped/toddler_walk.py`) supplied its gait, the nursery (original reference `../../biped/toddler_nursery.py`)
supplied growth by hand and the first hive (original reference `../../biped/toddler_hive.py`)
used a separate network. All three are refused as live creature adapters.
Advice remains available. No prior results are upgraded.

~~~powershell
python -m pandora grow "Use Pandora to grow a walking humanoid" --out spawn/local/toddler-new
python -m pandora verify biped/results/pandora_growth_02 --goal "Use Pandora to grow a walking humanoid"
~~~

The first answer (original reference `../../biped/results/pandora_growth_01/plan.json`) chose
"hive sense choice", outside the two options. The run stopped before
physics. Shortened the planner input to the original goal and two senses,
then reran. Plan (original reference `../../biped/results/pandora_growth_02/plan.json`) chose
pressure. Review (original reference `../../biped/results/pandora_growth_02/review.json`) correctly
withheld the walking claim. Two contexts of local Qwen3-1.7B Q8.

Measurements (original reference `../../biped/results/pandora_growth_02/evidence.json`) ·
Live traces (original reference `../../biped/results/pandora_growth_02/traces.json`) ·
Receipt (original reference `../../biped/results/pandora_growth_02/verified.json`)

Three paired starts, 50 decisions at 40 ms per arm, 12 trials. The local
plan selects which inherited readout samples a 12-tick flash carrying
segment pressure and joint velocity. One developed 32-cell network per
lineage is reused independently across joint inputs. Each motor has its
own recurrent shelf relay. Development completes before movement.
Each intervention changes one link and the physics continues. Peak
absolute differences in delivered motor torque (Nm) vs pressure follow.

| Line and start | Links | Choose motion | Cut intergroup links | Disconnect volume |
|---|---:|---:|---:|---:|
| 11 | 56 | 10.83 | 6.12 | 6.12 |
| 29 | 107 | 5.82 | 3.08 | 3.08 |
| 47 | 58 | 9.17 | 6.13 | 6.12 |

All nine comparisons changed pose. Fresh-process replay matched. The
workflow tests a channel choice, not whether Qwen made the best choice.
The selected colony genomes were bred to transmit signs. No gait was
trained here. Experimenter supplied sensors, scale, sampling interval,
elastic harness, body and tests. Pelvis ended at -14, -23 and +8 mm
along the forward axis. This answers a workflow question only.

Reopen if a new body, supplier change or goal can carry an old receipt,
or a replacement keeps the same forces during the intended cut.
