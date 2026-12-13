# Fly-style vision from small schools (thread started 2026-12-09, work 2026-12-12)

Person 12-09 21:09: "One thing that keeps failing is computer vision ... How could we create schools that will teach segmentation? I can
only think of tracing the natural evolution route and creating a good light detector that then gets bunched up with others and so on."
21:10: "Those signals will have to steer the whole insect somehow. So they will need a cause and consequence in their stored visual
memory." 21:11: "So causing needs a two way route. You see what you cause and you use what you see to try to cause the same pattern."

A fly does not segment objects. It has ~800 blurry pixels and a stack of simple detectors, each feeding a behaviour; figure and ground are
split by how things move ("common fate"), and its own movement is cancelled by a copy of its motor command (efference copy). So the ladder
follows the evolution route, one frozen rung on the shelf before the next, with the cause-and-consequence pair as the design core.

| Rung | Job | Status |
|---|---|---|
| 1 lamina | change per column (high-pass) | on shelf `vision/runs/glam_s*` (12-08). Missing: light ADAPTATION (divisive, for a robot camera's lighting) and ON/OFF split |
| 2 medulla | wide-field turning from neighbour columns + delay | on shelf `gmed_port_s*_c13` (12-08), ~0.9 sign at 2x, chance at ½x |
| 3 forward cell F | own command -> the flow it will cause (efference copy) | **done 12-12**, 3/3 (`vision/efference.py`, `eff_fwd_s*`) |
| 4 inverse cell G | wanted flow -> command (schooled only through frozen F) | **done 12-12**, 3/3 (`eff_inv_s*`) |
| 4b drum board | optomotor reflex u = c + G(-(f - F(u))) | **done 12-12**: free voluntary turns, mirror runaway; steadying weak (`vision/optomotor.py`) |
| 4c steadying cell S | reflex schooled closed loop in a dream run by frozen F, with real eye wander | **lead 12-12** (`vision/steady.py`): wobble ⅓ of G's (3/3) but slip 0.80-0.84 vs hand integrator 0.70-0.75; limited by the eye's false motion for still patterns (LOG 12-12 21:33, 21:4x) |
| 5 figure from flow | local flow minus predicted/wide-field flow -> a moving thing pops out (per-column residual) | next |
| 6 feature cells | looming, small moving target, dark bar, each steering a behaviour | later |
| 7 consequence | plastic links (neurons/plastic.py) tie a seen pattern to what followed (pain, food) | later |
| 8 2-D / robot | the same on a 2-D facet sheet from a camera; adaptation rung first | later |

Director update 12-12 22:35: rungs 0 (photoreceptor front, `vision/photo.py`), 1b (adapting lamina, `vision/adapt.py`) and 2b (medulla on still
scenes, `vision/stillmed.py`) were tried, 3 seeds each; the cleanest eye (3.5x less false motion) did NOT steady the bug better (3/3). The limit is
**speed constancy**: the same turn reads +-70% by texture (`vision/gain_probe.py`). Rung 2c (speed constancy) is next, then rung 5. Option 3 first:
a gain cell that uses the copy (own turns of known size) to estimate the current texture's gain. Log 2026-12-12 22:35.

Director update 12-12 23:15: rung 2c tried as a probe + template fit (`vision/constancy.py`, person 22:38 "use the latest findings on signal
processing"): it measures texture loudness (slow probe corr 0.8) but steadies worse (0.83-0.89 vs plain 0.70-0.72, 3/3). Steadying is recorded as
this drum's limit (every reflex 0.70-0.90). **Next: rung 5 figure from flow**, comparing columns as ratios to the shared wide-field flow so the
texture's loudness cancels, with the copy removing the bug's own share.

Earlier list (Director, 12-12 22:00, partly superseded):
0. **Light adaptation (rung 1b).** Still-scene false motion of the frozen eye: sd 0.051 across textures, mean -0.047 (a 0.2 drum turn gives 0.27). A hand
   adaptation in front of the eye cuts it to 0.017 keeping 0.23 of signal. School an adapting lamina (scaffold: that hand filter as teacher and
   control), re-school the medulla on it, re-run F, G, S. Bars: false motion sd <= 0.02, signal >= 0.8 of today's, ½-3x, 3 seeds; then slip <= 0.6,
   wobble <= 0.03.
1. (done 12-12 as diagnosis + S) Steadying is weak (slip 0.12 -> 0.09) because the loop is ~10 ticks late. Try: G schooled to anticipate (target LAG shorter), or a
   faster eye at 2-3x; check whether a fly-like lower loop gain plus the copy beats it.
2. Rung 5: a per-column version of F (the copy predicts each column's flow), so a small object moving on its own is the per-column residual.
3. Put the copy into the flying fruit fly (fly/fly.py turns by halteres + hand flow): replace the hand flow with eye flow minus F.
4. Adaptation rung for a real camera.

**Update 12-13 02:55 (rung 5a, figure from flow).** Shelf eye finds a figure on a moving background 0.32-0.35 (chance 0.25), camouflage control
higher; a local-motion medulla school (`localmed.py`, s1/s5/s6) 0.33-0.39, failed 3/3; hand Reichardt baseline per column corr 0.14-0.28 with
true local motion, worse at 24-32 columns. Column motion is dominated by local texture loudness (rung 2c's fault, unaveraged). Next: opposing
motion by SIGN (fly FD cells), not magnitude. LOG 2026-12-13 02:21.
**Update 12-13 03:45 (rung 5b, opposite direction).** Sign cures the camouflage false alarm but the shelf medulla knows the direction under a
one-column figure only 0.58-0.62 (hand 2-neighbour detector 0.73-0.80); 6 direction schools (warm/fresh x 3 seeds) 0.45-0.61. The medulla
slice pools 2-3 columns. Next: a short-reach medulla (bar >= 0.72), then a tracking memory for the locator. LOG 2026-12-13 02:40.
**Update 12-13 04:55 (rung 5c).** Correction: not blur. An ideal hand one-tick-change code scores the same 0.57-0.59; the lamina's one-tick
change drops local direction (noise kept, steady pattern lost). Short-reach medullas (6) and sharper change laminas (3) fail. A band-pass
lamina (`sharplam.py TGT=bp`, glam_bp_s1-3) restores it: 0.68-0.74 at 1-3x, 3/3 (pool lead). Next: a medulla schooled on glam_bp.
**Update 12-13 06:20 (rung 5d).** Medulla on glam_bp (gmed_port_s{1,5,6}_bp): wide-field kept (0.84-0.96 at 1-3x) but per-column direction
0.51-0.58, also with a per-column sign school (gmed_local_bpsign). 15 medulla schools tonight <= 0.63. Owner choice needed for rung 5:
hand two-point correlator scaffold / two-stratum medulla / brightness contrast instead. LOG 2026-12-13 rung-5d entry.
**Update 12-13 (rung 5e, owner's choice: two-layer medulla).** Delay + compare on glam_bp (twolayer.py, warm/cold x 3 seeds): direction
0.37-0.59, wide-field drops; in s5 D is a clean delayed copy (corr -0.83) and C still fails. The compare (product) is the limit. Next needs the
owner: hand two-point correlator scaffold.
**Update 12-13 (rung 5f, owner: hand two-point scaffold).** fixate.py live board: scaffold locator 0.20-0.27 front (none 0.17, oracle 1.00,
brightness 0.44-0.57 but also on camouflage). Locator, not detector, is the gap. Next: evidence pooled along the path (tracking memory shifted
by the efference copy). LOG 2026-12-13 10:35.
**12-13 10:58: rung 5 (figure from flow) PAUSED by the owner** (Director card "Choose what to do with figure-from-flow after the scaffold
failed": "Pause figure-from-flow"). Recorded as the 12-column eye's limit. Ladder moves on: efference copy in the flying fly (fly/fly.py).
**Update 12-13 13:00 (rung 6: copy in the flying fly).** fly.py FLOW=eye (own rotation in the flow) halves calm fruit; ExactCopy restores it.
Shelf follow cell as the copy fails (and schooled, copy_school.py, too) because it is ~20-30% too big at small inputs; over-sized copies
are catastrophic, under-sized harmless (L101). Shelf cell x0.6 (CSCALE, hand scalar) = ExactCopy calm, holds 0.5-3x; gusts weaker.
Next: learn the copy's size from its own residual (retire CSCALE); then the rhythm-fly cog-turn bed. LOG 2026-12-13 11:12.
