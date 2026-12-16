# A thousand births, one direction

All 1,000 first moving commands rounded to 323°. Unrounded headings spanned 323.386442° to 323.386686°. At two seconds the spread had shrunk to about 0.00000023°. The tested microscopic differences converged. These are command angles, independent of magnetic north.

## What supplied the direction?

The [current readout](../volumes/curious.mjs) adds each spring's signed unit vector weighted by its bend. The 107 vectors have a nonzero planar sum of (10.333, 7.701). Equal bends therefore give an input at 323.303°. In a quiet, ring-disconnected control, reversing list order preserved the 323.311° motor heading. Exchanging the two endpoints of every spring kept the physical points and lengths fixed and flipped the input exactly. The motor then pointed at 144.103°. This identifies a dependence on bond orientation. Whether that sign should represent an inherited polarity is a design question. The genome and live robot were left unchanged.

## A memory can outlast its influence

Pandora used Mendel's validated two-ring genome in the live volumetric runtime, with network access disabled. Each birth varied the initial bend of every spring independently within ±0.000001, uniform, seeds 16122026 through 16123025. No inherited experience. At 10 Hz, fork each two-second-old state into three copies. Supply four seconds of velocity at 5 cm/s, its opposite, or zero. Assign 250 births per axis at 0°, 45°, 90° and 135°. All other sensory ports remain absent, light constant. Commands do not affect these imposed samples. Each copy then receives identical stillness for 20 seconds.

| Time after movement | Median separation | Pairs at least 10° apart |
|---|---:|---:|
| 0.1 s | 117.02° | 1,000 |
| 1 s | 78.10° | 1,000 |
| 3 s | 27.74° | 750 |
| 10 s | 2.31° | 0 |
| 20 s | 0.61° | 0 |

All pairs issued movement at each probe. At 20 seconds the two commands in every pair rounded to 324° and 325°. Every quiet copy rounded to 324°. These are four exposure contrasts repeated across initial conditions, not 1,000 different environments. They show adaptation and retention under the existing rules. They do not establish that the creature learned a new goal.

## Could a body use what remained?

For one birth per axis, removing familiarity reduced the initial opposite-history gap to less than 1°. Removing both familiarity and ring readout erased it. Ring-only transplants into the same quiet state changed 95–125 of 150 commands in four paired, 15-second planar twin trials. Only the twin's own velocity returned to the brain. The greatest separation between transplant paths was 1.615 mm. Disconnecting ring readout or duplicating the same state gave identical trajectories. No physical T1 test. Small differences in motor rounding can make command counts look much more consequential than the path difference.

## Reproduce

From the repository root in PowerShell, use a fresh output directory for a full rerun.

```powershell
$goal = (Get-Content -Raw frankenbolt-births/request.json | ConvertFrom-Json).request
python -m pandora grow "$goal" --body Frankenbolt --test births --out births-new
python -m pandora verify births-new
python -m pandora.birth_controls births-new
node frankenbolt-births/orientation.mjs
```

Verification reconstructs all initial hashes, recomputes summaries and checks six births exactly in a new worker. The separate controls command reruns history cuts and rolling bodies. [Prediction](../log/2026-12-16/0000-thousand-births.md) · [Birth records](births.jsonl) · [Summary](summary.json) · [Controls](controls.json) · [Orientation](orientation.json)
