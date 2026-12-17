# Does activity grow circulation that changes activity?

Owner goal. Keep growing! Can the volume grow its own circulation, with
activity shaping the flow and the flow shaping activity? This makes me
think of brain mris with the water flow threads

Before running at 4a65c8b1. Reuse L237's reversal control and [tracer
accounting](1549-flow.md). Oppenheimer's [body study](../2026-12-11/0932-tissue-feedback-changes-live-contacts-at-two.md)
warns that changed gain need not affect activity. Intervene in both
directions. Supply an excitable 3D block, random initial phases and
a plasticity rule, zero directed weights. No prescribed loop, external
pacemaker or repeated input. Predict four-step non-retracing returns
and some repeat laps in live flow. Demand actual transported mass,
then compare firing and later directed weights with uptake sensing
disabled from the same state. Hold the amount released per spike fixed.
If only the drawing changes, the feedback claim fails. Count extinctions.
Exploratory seeds 0 to 7, repeat 8 to 31. Isolated substrate, no body.

## Follow-up prediction

The tick 24 cohort showed no single decision requiring its own
four-step dose. A search over release ticks 0 through 63 on seeds
0 to 7 found 0, 2, 0, 2, 3, 5, 2, 2 potential flips. Freeze this wider
window for seeds 8 to 31. Predict at least one actual flip in a majority
of those volumes. Replay each candidate by subtracting only its own
four-step uptake from the receptor after transport, preserving all mobile
material. Check changes to later routes as well as the immediate spike.

## Mechanism and controls

Mendel validates the local rule. Pandora supplies a 6 by 6 by 4
block and the initial phase map. Each site
starts in one of four equiprobable phases. Firing releases one unit,
then two refractory ticks lead back to readiness. A ready site needs
one firing neighbour, or two if local uptake reaches .075. With each
tick, directed contact strength retains 90 percent and gains one
when its source fires now and its neighbour fires next. The existing
flow operator divides the mobile inventory by positive net contact
strength. It stays put without an exit. Uptake consumes one eighth
after each step. No paths, return detectors or scorer in the tissue.

The four-phase rule favours short recurrent waves. The block contains
many possible squares from the start. What grows is directional
conductance on existing faces. The synchronous start control goes
quiet with zero directed routes. Random phase differences matter.

## What came back

At tick 24, follow only newly released mass through four distinct
sites back to its source. Multiply the actual successive fractions
and survival up to arrival, before uptake. Count a second lap only
for the identical ordered route over the next four ticks. Exclude
standing, bouncing and longer paths. These are conservative lower
bounds on returning material, with no counting of geometric loops
without flux. On each row both feedback and transport continue unless
explicitly interrupted.

| Arm | First lap mass | Second lap mass | Quiet at tick 32 |
|---|---:|---:|---:|
| Coupled | 25.873 | 2.430 | 0/32 |
| Mute sensing at 24 | 25.646 | 3.342 | 0/32 |
| Reverse drift at 24 | 43.898 | 5.565 | 0/32 |
| Never grow conductance | 0 | 0 | 11/32 |

The first three arms share 966 units at release. The last starts over
with plasticity off and releases 193. Corrected its initial measurement
to keep growth disabled during observation too. All 32 coupled volumes
had some second-lap mass. Muting sensing changed firing and later
outgoing fractions in all 32. Reversal increased pooled repeat mass.
No evidence that the default direction maximizes return or usefulness.

## Did a site's own dose matter?

The wider repeat found 56 decisive events on 23/24 seeds. Exploration
found 16 on 6/8. All 72 one-tick receptor interventions changed at
least one flow distribution four ticks after the flipped spike.
The physical inventory is identical on the intervention tick. Repeated
ticks within a block are dependent. These rare events explain only a
subset of feedback. No claim about performance, real anatomy or MRI.

![Projected returns and one intervention](circulation.svg)

Seed 1 at tick 5. From (1,0,3) the material passes (1,1,3), (2,1,3),
(2,0,3) and reaches home at tick 9. Uptake .078662 includes .010468
from that loop. Subtracting that amount at the receptor drops the
dose below .075. The source fires and twelve cells distribute flow
differently four ticks later. A separately labelled passive tracer
constrained to those same exits reproduced the computed dose.
The highlighted loop need not complete another lap.

    python -m pandora.circulation_school
    python -m pandora.circulation_plot
    python -B -m unittest pandora.test_circulation_school pandora.test_flow_school pandora.test_medium_school pandora.test_priority_school pandora.test_valve_council pandora.test_branch_field pandora.test_branch_relay pandora.test_branch_valves

32 tests passed including growth, operation and restart in fresh
interpreters restricted to the two implementation files after setup.
[Verification lead](../../debt/pool/2026-12-17-growing-conductance-from-local-spikes-produces.md).
Next vary refractory duration separately from transit time and ask
whether the most influential route length changes.
