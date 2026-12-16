# A direction written into the seams

**1,000 matched births · 3,000 histories · 8 final patterns among exposed copies**  
All first moving commands rounded to 323°. No quiet copy switched a seam. The same movement history led to the same final signs across all 250 microscopic variants assigned to its axis. In this experiment, orientation is a persistent part of the effective geometry. Node positions, spring lengths, connectivity and genome remained fixed throughout each lifetime.

![Recorded paths in the planar twin](paths.png)

## What changed

Pandora ran the original T1 volumetric worker with [one local extension](../volumes/seams.mjs) supplied by [Mendel's genome](../mendel/seams.py). Each bond compares its bend to the average over the two endpoint neighbourhoods, including itself. The difference passes through a one-second exponential filter. At +0.10 the local rule reverses an original bond. At −0.10 a reversed bond can flip back. The next frame reads the new axis for both motion familiarity and the motor field. These choices were supplied. No target heading, teacher, clocked flip or reward entered the rule. The T1 website, robot and saved live states were left alone.

[Prediction](../log/2026-12-16/0000-seam-births.md) · [Earlier experiment](../frankenbolt-births/README.md) · [Request and genome](request.json) · [Births](births.jsonl) · [Summary](summary.json)

## Matched trials

Reused the same 1,000 hashes of 107 independent uniform initial bends within ±0.000001. At 10 Hz each brain spent two seconds at rest before forking. Inputs were 4 s at 5 cm/s in either direction along one assigned axis, or silence. The next 20 s supplied zero velocity. Light stayed constant and other external ports were absent. This is imposed sensory history. All 1,000 pairs requested movement at each probe. Angles are circular distances before command rounding.

| Seconds since exposure | Median difference, fixed | Median difference, plastic |
|---:|---:|---:|
| 0.1 | 117.02° | 179.39° |
| 1 | 78.10° | 177.47° |
| 3 | 27.74° | 176.65° |
| 10 | 2.31° | 175.96° |
| 20 | 0.61° | 175.62° |

**Transplant.** Only the final signs passed to fresh brains. Zero bend, familiarity, activity, ring state and seam pressure. Freeze further flips and mute ring readout. After two seconds of silence the median gap was 176.01°, above the prespecified 10° threshold for every pair. The 1,000 births test sensitivity to starting noise. There are four distinct paired exposure conditions.

| Imposed headings | Seams reversed out of 107 | Fresh heading with signs only |
|---|---|---|
| 0° / 180° | 52 / 39 | 164° / 348° |
| 45° / 225° | 45 / 43 | 233° / 39° |
| 90° / 270° | 40 / 52 | 276° / 101° |
| 135° / 315° | 41 / 51 | 317° / 141° |

## What wrote the preference?

[Controls](interventions.json) used one representative per axis. Freezing polarity reproduced the previous brain's exact intents. Removing direction-selective familiarity stopped every flip even with the memory rings connected. Removing the ring readout alone preserved 170–179° gaps approximately. Removing both traces erased the gap. A single 100 ms exposure flipped zero bonds in the four positive directions. Half a second flipped 6–12. A new process restored a mid-exposure checkpoint exactly for each tested axis. Swapping signs while preserving other memories exchanged preferred headings. Returning the signs to their original orientation brought all eight probes to 324° or 325°.

**First experience dominates.** In eight follow-ups, reversing the exposure after the first 20 s pause moved the sign-only heading by at most 12.73°. Some bonds switched back. The whole preference resisted reversal. This is evidence for an imprint under this rule. It does not show general retraining, individual personalities or lasting retention under arbitrary input.

## When the action changes the next sensation

One opposite-history pair per axis then rolled for 15 s in independent noiseless copies of the planar twin. Motor commands used the T1 encoder. Only each twin's own velocity returned. Plasticity stayed on. The four final separations were 40.0, 52.0, 51.8 and 40.1 cm. The [fixed controls](../frankenbolt-births/controls.json) all ended below 1 mm. [Results](rolling.json) · [0°](twin-0.json) · [45°](twin-45.json) · [90°](twin-90.json) · [135°](twin-135.json).

With no imposed motion, births 0 and 999 [rolled freely](spontaneous.json) after their two-second baseline. Both first switched after 1.2 s, both made 25 flips, and all 150 commands matched between births. At 15 s each was 21.23 cm from its own frozen-polarity counterpart. [Plastic](free.json) · [Fixed](fixed.json). Physical performance on T1 remains untested.

## Reproduce from repository root

~~~powershell
$goal = (Get-Content -Raw frankenbolt-seams/request.json | ConvertFrom-Json).request
python -m pandora grow "$goal" --body Frankenbolt --test seam_births --out seams-new
python -m pandora verify seams-new
python -m pandora.seam_controls seams-new
~~~

Verification checks all initial hashes against the original experiment, recomputes the summary and reruns six births exactly. The controls command independently checks four restarts, fixed replay, cuts, order effects and rolling. The [figure script](plot.py) renders the four local traces with Playwright and Chrome.
