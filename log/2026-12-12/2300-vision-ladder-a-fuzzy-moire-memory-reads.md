## 2026-12-12 23:00 — Vision ladder: a fuzzy moire memory reads texture loudness; nudging the reflex with it does not steady better


Person 12-12 22:52 (project chat): "Maybe it should be more fuzzy, like an abstract imprecise memory just to nudge the signal tuning", then
"Moire?". Session claude:qrvqbe. Scripts `vision/band_probe.py` (probe), `vision/moire_gain.py` (memory + board). Raw:
`vision/results/moire_gain_f{1,2,3}.json` / `.log`.

**Probe** (64 drums, first textures; true loudness from a held 0.2 turn): beating the still image against built-in gratings of k = 1..4 cycles
per eye (texture power per band, shift-invariant): corr with loudness k=1 +0.14, k=2 +0.21, k=3 +0.48, k=4 +0.62; contrast +0.71; fine/coarse
difference ratio +0.62. Linear map (band shares + contrast) fit on 32, held-out 32: corr 0.89, spread 0.70 -> 0.31.

**Memory** (plain least-squares tensor on [1, shares 1-4, contrast]; gratings = fixed geometry), fit per seed on 3 x 64 training textures at
eye 1/2/3x, tested on 64 fresh textures at 2x: corr 0.93 / 0.87 / 0.84, spread 0.82 -> 0.30, 0.77 -> 0.38, 0.94 -> 0.51 (seeds 1/2/3).
**So the eye's loudness is predictable from what the texture looks like, without moving.** (Lead; one eye, s1.)

**Board** (fresh episodes; nudge g <- g + (memory(image blurred over 10 ticks) - g)/TN, TN tuned: 60 in 3/3; world flow read as
(f - g F(u))/g; hand integrator): slip at eye 2x, cell 2x, plain -> moire: 0.74 -> 0.76, 0.70 -> 0.73, 0.72 -> 0.76 (F seeds 1/2/3); over all eyes
and densities plain 0.57-0.83, moire 0.54-0.87. Settled signed residual a little smaller with the memory (0.52 -> 0.48, 0.39 -> 0.34, 0.40 -> 0.33).
Not better: **failed** as a steadying aid (3/3), consistent with the template fit (LOG 22:5x rung 2c).

**Reading.** Two independent ways of measuring the texture's loudness both work as measurements and both fail to steady the bug. So the gain
spread, though real, is not what caps steadying; lateness (first 20 ticks 0.85-0.90 of the drum) and jitter are, and the single-frequency
control's small gain (0.62 -> 0.58, one seed) fits that. Steadying stays recorded as this drum's limit. The moire memory is kept as a lead for a
SPEED READER (how fast is the world turning, whatever the texture), which figure-from-flow and the robot camera need; it goes to the pool.
