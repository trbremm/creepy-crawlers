# Can an expected need reach a different action?

Prediction before running. A transient at the food pole should affect both
seek and the intervening trail strip, even though no source touches trail.
Cold at the other pole should shift the same contest toward warmth. Preserve
the prior winner readout. Test the same visual inputs with the glands muted,
local gains replaced by their mean, and sensitivity fixed. If the mean
matches, spatial detail may be dispensable. If fixed matches, persistence
learning may be dispensable. Check whether a spider can still interrupt.

Lookup and reuse. L24 suggests normalized spread. L231 suggests swaps and
phase controls. Use the actual Aster gland solver and Quill's trained
EffortCell connections. No new action arbiter. The experimental injection
is an imposed need signal, separate from ordinary sensory input.

The first six probes showed identical decisions under fixed sensitivity.
Follow-up prediction before running. Train one food cap on six small precursors
followed by increased hunger and its twin on six followed by relief. Transplant
only sensitivity onto rested copies. A single identical small hunger pulse
should then change at least one choice across five scent strengths. If no
choice changes, retain the failure. No gain tuning.

## Reproduce

Run python -m pandora grow "Probe expected needs" --body InkCritters
--test quill_glands --out spawn/local/gland-probe then python -m pandora
verify spawn/local/gland-probe. [Trace](../../results/2026-12-18/1928-gland-probes.json) uses side 0
for food and 1 for warmth. Samples give tick, seek, trail and warm readouts.

## What was injected

Aster's two caps occupy 16 input sites each at opposite ends of 144
EffortCell vertices. The geometry is supplied because the strips ship
without coordinates. The two fluids occupy those same sites, with Aster's
own distance-normalized transport graph distinct from the learned neural
edges. Only existing afferent weights change. The food receptor sign is
positive in seek and trail and negative in warm. Cold has the opposite
sign. The rest of Quill, including flee, uses its existing drives. Eye
learning is disabled with neutral contacts. One strip seed at 1x.

On fixed sensations, inject .2 to .9 over eight ticks into one cap.
No direct secretion at trail. Fluid arrived there after the second settle.
At tick 10 the food pulse selected seek, trail, trail at scents .12, .14,
.16. Cold selected warmth throughout. Muting matched parent scores on every
tick. Disconnecting only trail changed .14 food to seek. Reversing receptor
signs exchanged all six winners. An incoming threat at tick 24 won in 3 to
4 ticks. Reload after tick 3 matched all recorded choices and samples.

## Limits and next comparison

The spatial mean differed on only 5 of 216 choices and matched all six at
tick 10. Fixed sensitivity matched all 216. No demonstration that spatial
precision improves action. The twin transplant produced sensitivities
1.2022 and .0563 and moved the trail minus warmth gap by up to .0014314
but changed 0 of 75 choices. Freezing adaptation removed the sensitivity
difference. The test isolates one-step persistence, with no supplied future
at inference. No proof of anticipating hunger, learning receptor signs,
choosing a sequence or improving a moving animal.

Next let a disappearing cue precede a delayed deficit in one world and
relief in another. Hold current deficits identical. Require opposite
preparatory actions before the deficit, compare to mean and fixed glands,
and test a surprise predator with the same initial state.
