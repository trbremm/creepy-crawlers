## 2026-12-12 22:40 — Vision ladder rung 2c: speed constancy by a probe and a template fit, design and predictions


Follows LOG 2026-12-12 22:35 (speed constancy is the limit). Person 22:38: "What about using the latest findings on signal processing as
inspiration" (read as tonight's ear work: template fit from memory, own units, seam width as memory dial, hardest first). Script
`vision/constancy.py` (docstring = design). Session claude:qrvqbe.

**Control first** (`vision/constancy_control.py`, F seed 1, hand integrator tuned per world on dev episodes): with textures of one spatial
frequency the eye's spread across textures drops from 69% (mixed) to 39% (2 cycles per eye) / 32% (3 cycles), and the hand reflex steadies
better: slip 0.62 -> 0.58 (grating 2), settled signed residual 0.35 -> 0.08; grating 3 reaches 0.46 but only by losing voluntary turns (kept
0.61). One seed, one episode set: supports the reading, a lead. Lateness (first ticks after a change) is untouched.

**Design.** The bug adds a small known probe to its command (+-0.15 random telegraph). A second copy of the frozen forward cell predicts the
probe's flow (the template); the eye's flow is fit to it by a leaky least-squares (memory TG); the fit is the texture's loudness g; the world's
flow is then read in own units, (f - g F(u)) / g, and fed to the hand integrator or to G. Arms: plain, probe only, probe + fit (hand), probe +
fit (G); all gains tuned on dev episodes per arm; fresh test episodes; F/G seeds 1-3; eye s1 1/2/3x, s5 2x; cells ½-3x.

**Predictions.** (1) probe + fit beats plain on slip by >= 0.08 at eye 2x in 3/3 (plain 0.70-0.75), reaching <= 0.62. (2) the probe alone
costs slip (+0.02 to +0.05) and wobble (it moves the bug). (3) voluntary turns kept 0.85-1.2. (4) G variant no better than hand (G's lateness).
Would change my mind: if the fitted g does not vary across drums (sd < 0.1) the probe is too small or TG too long to see a texture.

### Result (`vision/results/constancy_f{1,2,3}{,_slow,_slow_small}.json` / `.log`, `constancy_control_*.json`; check `vision/constancy_check.py`)

Eye s1 2x, cells 2x, fresh episodes; slip / settled signed residual / wobble / kept (F/G seeds 1, 2, 3):

| arm | slip | signed at rest | wobble | kept |
|---|---|---|---|---|
| plain hand integrator | 0.72 / 0.70 / 0.72 | 0.30 / 0.34 / 0.49 | 0.038-0.057 | 0.99-1.10 |
| fast probe only (+-0.15, 3-6 ticks) | 0.78 / 0.77 / 0.78 | 0.28 / 0.32 / 0.49 | 0.048-0.065 | 0.96-1.13 |
| fast probe + fit, hand | 0.89 / 0.89 / 0.87 | 0.27 / 0.38 / 0.25 | 0.065-0.082 | 0.85-0.87 |
| fast probe + fit, G | 1.11 / 1.29 / 1.07 | 0.38 / 0.30 / 0.40 | 0.090-0.129 | 0.90-0.95 |
| slow probe (15-30 ticks) + fit, hand, A 0.15 | 0.85 / 0.89 / 0.84 | 0.18 / 0.24 / 0.18 | 0.077-0.084 | 0.92-1.02 |
| slow probe + fit, hand, A 0.08 | 0.83 / 0.85 / 0.88 | 0.28 / 0.31 / 0.20 | 0.071-0.083 | 0.86-0.98 |

Does the fit measure the texture? (`constancy_check.py`, 64 drums, true gain from a held 0.2 drum turn, true sd 0.73 of the mean): fast probe
fit corr 0.57-0.62 with the true gain and reads it 3-5x too small (the eye passes fast flicker weakly); slow probe corr 0.78-0.81, size 0.6-0.8.

**Against predictions.** (1) probe + fit beats plain by >= 0.08: **failed** 3/3 in every variant (it is 0.11-0.17 worse). (2) probe costs slip:
held (+0.05-0.07). (3) kept: held except fast fit (0.85-0.87, edge). (4) G no better: held (much worse). Change-my-mind test: g varies (sd 0.27-
0.52 across drums), so the probe does see the texture.

**Reading.** The template fit works as a measurement when the probe has the drum's timescale (the BOLT ear lesson again: it carries when the
variation is the same dynamics scaled; the fast probe is a different flicker band and reads a different gain). It does fix the size at rest
(signed residual 0.18-0.24 vs 0.30-0.49), but the probe's own motion and the division by a noisy estimate cost more than they give. In this
drum every reflex we tried (G, S, hand, hand on a clean eye, hand with the fit) lands at 0.70-0.90 of the drum: lateness (first 20 ticks
0.84-0.87) plus texture gain.

**Decision (Director).** Stop tuning the steadying reflex; record it as the known limit of this 12-facet drum (best: hand integrator 0.70-0.75,
or the quiet steadying cell). Move to rung 5, figure from flow, designed around the lesson: compare columns as RATIOS to the wide-field flow
they share at the same moment (texture loudness then cancels, like the own-units input of the BOLT ear), and use the copy to remove the bug's
own share. Rung 5's acceptance bar is set in its design entry.
