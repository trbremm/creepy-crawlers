## 2026-12-19 13:08 — Which pillbug touches the stone?

Prediction before running, lab 402, #461, e8d821d68. I expect the first
motor-only overlap in a quiet sub-diameter gap after path divergence.
An active-first or shared failure would change my mind. Intervenability:
vary only rolling cost within each pair, retain the original tolerance,
fixture order, mirror and time controls. Keep the failed step and compare
its predecessor with the flat run. Stop at isolation, no physics patch.

Lookup found no shelf match. Pandora growth suggested joint tool repair,
which does not diagnose geometric contact. Reuse the
[original motor bill and negative implant control](../2026-12-13/1206-pillbug-rolls-on-bolt-s-motor-bill-mass.md)
as context. Probe the actual default frozen board separately.

### Reproduction and outcome

Node 22.17.1, Windows, local synthetic simulation. No hardware, training,
controller changes or model calls. From this branch, use a fresh filename.

    node pillbug/gap-cost-audit.mjs fresh.jsonl
    python pillbug/check_gap_cost.py fresh.jsonl
    python pillbug/check_gap_cost.py

The [harness](../../pillbug/gap-cost-audit.mjs) loads gap-probe.mjs
in original order twice, injecting an explicit rollCost only in its gap
animal constructor. The other BOLT and hillside controls stay unchanged.
A hook records the first failed overlap assertion per run and lets that
run continue. Any other assertion remains fatal. The first attempt stopped
before any simulation on CRLF matching. Normalizing the source line endings
fixed the hook. After collection I removed unused undefined snapshot keys
and added an output overwrite guard. The independent Python check reads the
[108 records](../../pillbug/gap-cost-461.jsonl) and tests the observed failure pattern.
It describes the bug and should change when the solver is repaired.

Flat passed 54/54. Motor passed 48/54. All 18 active and 18 reflected
active cases passed per cost, including the original mirror checks. Quiet
means avoid=false with feelers otherwise unchanged. The probe has no
mirrored quiet arm. Only motor quiet failed, for all three fixtures at
each of the two sub-diameter openings. First violations are one-based
20 ms ticks. Positive depth means inside the 0.196 m combined radius.

| Gap ratio | Fixture / seed | Tick | Seconds | Depth nm |
|---|---|---|---|---|
|0.85|23 / 1|737|14.74|21.879|
|0.85|71 / 2|736|14.72|11.095|
|0.85|121 / 3|756|15.12|22.511|
|0.98|23 / 1|1449|28.98|15.556|
|0.98|71 / 2|1443|28.86|15.696|
|0.98|121 / 3|1496|29.92|15.552|

First in probe order, fixture 23 differed in position from flat at tick
16 (exact comparison). At 737 the upper stone at (1.32, 1.0156) was
0.19599997812093312 m from the centre. Both the preceding tick and flat
at 737 met the unchanged 1e-8 m allowance. Motor reserve was 0.000928
against 0.714836 flat. Both counted 2,607 contacts. Earliest by elapsed
time was fixture 71 instead. At ratio 0.98 the preceding snapshots already
penetrated roughly 7.8 nm, still inside tolerance.

This isolates an assertion failure at near rest. It does not show passage
through stone, generalize to implant brains or establish which substep
introduced it. The motor bill changes reserve and the path diverges.
Check the low-speed rejection in docs/sphero/twin.mjs sweptCircle next.
The first failing frame averaged 4.77e-6 m/s, below the 1e-5 m/s speed
cutoff, but a frame average cannot establish substep velocity or contact
branch. Record each 5 ms substep before changing any tolerance.

Codex assisted prediction, tooling, execution and analysis. No other
assistant used for this test. Original report by claude:qm5dzb. Lead for
technical debt only. No repair, verdict, replacement, or full regression
claim. Hand off the failing fixture and preserve the original controls.
