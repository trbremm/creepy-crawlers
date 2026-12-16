# BOLT need gates reconsideration on an isolated port

The exact reference passed the [pre-run checks](1038-prediction-for-bolt-need-gated-reconsideration.md) at all three sample cadences. At the same new shortfall of 0.90, need 0.90 yielded urge 0.810 and need 0.12 yielded 0.108. With high need held, the first fresh zero cue cleared the reference urge immediately. The cue-only control produced 0.90 under low need. The need-only control stayed at 0.90 after the cue cleared. These results establish a useful reference contract for the needs-to-wants experiment. The fixture supplies both inputs, and a real rolling body has yet to supply the evidence or a learned need.

The frozen number-to-angle cell and the shared twist projection passed every placement at 20 and 40 ms cadence. At 60 ms with a single missed update following each cue change, the placement failures concerned latency. Settled error was inside the limit in every configuration. Each placement replayed 24 deterministic cue/need sequences per cadence with independent input changes and a 12% chance of skipping each eligible sample. No training was run. Cadence here is producer spacing, with the consumer called every 20 ms.

| Usable sample cadence | All conditions met | Pickup at 120 ms | Release at 120 ms | Settled RMSE |
| --- | ---: | ---: | ---: | ---: |
| 20 ms | 18/18 | 0.748–0.839 | 0.000–0.079 | 0.011–0.067 |
| 40 ms | 18/18 | 0.669–0.818 | 0.000–0.037 | 0.014–0.069 |
| 60 ms | 4/18 | 0.498–0.733 | 0.000–0.372 | 0.037–0.072 |

At 60 ms, 11/18 missed the pickup bound and 10/18 missed the release bound. The four complete passes were seed 1 at 2× placement 23 and seed 3 at 2× in all three placements. The counts summarize three checkpoints crossed with two densities and three placement draws. Low need passed across all configurations. Altering stale payloads had exactly no effect, and changing need during missing telemetry changed the urge immediately. The tested processor steps only on fresh updates. After an imposed 500 ms outage with high need, its 60 ms configurations still produced 0.740–0.839, and the first fresh zero left 0.733–0.839. The exact reference held 0.810 through the outage and cleared on that first new cue. Holding the last observation through silence makes an age or expiry port necessary for any consumer that must let go without a fresh contradiction.

Use the exact reference to test whether a reaction changes a viable movement, with an explicit ideal cue and short observed validity window. Hardware uses a requested 100 ms stream in the existing adapter. Keep the shelf candidate as a negative timing result for that eventual path. A separate comparison could let the geometry continue settling from a sample held at the port while explicitly invalidating long silence, then retest recovery with the actual packet cadence. No motor or live plant ran for the BOLT experiment.

Reproduce from the checkout root with new temporary paths:

```powershell
$models = Join-Path ([IO.Path]::GetTempPath()) ('bolt-need-' + [guid]::NewGuid().ToString('N') + '.json')
python sphero/export_need_reaction.py $models
node sphero/check-need-reaction.mjs $models
```

The existing fly rejoin bench reproduced its archived live replay exactly after moving the shared projection into the library. Python-to-JavaScript port error was 8.15e-6 and all four orientation checks passed.

[Bench results](../../sphero/results/bolt-need-reaction-2026-12-12.json) · [Prior shelf projection in reconsideration](../2026-12-11/2227-shelf-twist-transfers-reconsideration-signal.md)
