## 2026-12-13 01:31 — BOLT late repeat braking rescues sixteen simulated returns


The [frozen prediction](0130-bolt-prediction-for-frozen-late-braking-on.md) held. node volumes/bolt_pascal/exam.cjs volumes/bolt_pascal/results/exam.json then node volumes/bolt_pascal/verify.cjs. [Reproduction and port](../../volumes/bolt_pascal/README.md), [exam and first full rescue](../../volumes/bolt_pascal/results/exam.json). Actual moving Knock Twice simulation pinned at 99e4e9e9 with a temporary wrapper. Three frozen sets, two floors, 12 new angles/noise worlds each reused at 45 and 49 ticks. These are matched trajectories, not independent brains. No BOLT source or live controller changed.

| Gap | Baseline retreat by +80 | With brake | Rescues | Losses | History removed |
|---|---:|---:|---:|---:|---:|
| 45 | 64/72 | 71/72 | 7 | 0 | 0/72 |
| 49 | 60/72 | 69/72 | 9 | 0 | 0/72 |

Nominal floor remained 72/72. Slick seed 1 rose 22 to 24, seed 2 stayed 24, seed 3 rose 6 to 20 out of 24 each. No missed or extra events, walls or expiry failures. All four misses signed correctly at +5 but ended 0.44-14.57 mm on the approach side. All 288 control trajectories at gap 36, gap 55 and single hungry/fed matched the original tick for tick. Removing just the new latch effect restored all 144 original trajectories. No-history disables repeat salience and the new branch. The direct latch using the same delay observations exactly matched every expanded trajectory at lower arithmetic cost. Pascal supplies neutral expansion, the extra history readout and brake supply the behavioral improvement. No independent Pascal contribution to the gains was shown.

First rescue, seed 3 slick world 79200 gap 45, tick 150, identical prefix, wheels [0,0] to [-100,-100]. At tick 230, +10.81 to -12.38 mm. Verified by rerunning both full traces. The brake is a diagnostic scaffold using simulated ideal velocity during pending choice. No physical safety claim. This addresses sign-correct short travel, leaving weak detection failures open.

Next BOLT decision. Test whether the 40-49 latch earns its keep over simply braking on any recognized repeat. Freeze the brake and compare the direct old-history port, late-only and all-repeat braking across fresh gaps 6-55 with angle, floor, fed and tired controls. Record unintended first movement, stopped events, returns and overshoot. Keep the light-memory degree-elevation experiment separate.
