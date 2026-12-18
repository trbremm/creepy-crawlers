# Growing the distal reader with Fusion

Prediction for #327 at eb817af9. Reuse L193, Chronos combined reception
and the exact four-way assembly from 1635. Argiope's address conflict
test compares recorded pairs and cannot grow a receiver. I expect the
continuous history on the D to CD to ABCD face to remove startup errors.
Fit additional local inhibition by minimizing familiar drive during
development while retaining inherited contacts. Earlier stages themselves
contain taps, so this could suppress new external signals too.

Contrast late, history only, learning only and both. Freeze at the last
join without a mute interval. Compare silent continuations with identical
states receiving a unit impact at tick zero at each address, delayed,
weak and repeated impacts. Score all ticks at the inherited 64 +/- 2
delay. Credit learning only for fewer false readings at preserved hits
against history alone. Use 11 for development and reserve fresh assembly
seeds 211, 223, 227. No closed-loop or biological inference.

Development 11. History halved 101 silent extras to 51. Online normalized
habituation reduced them to 23 and missed every immediate tap. New test
before reserved assemblies. Supply the growing A to AB face with two
interior planes one and two layers behind the input. No access to impact
sites, messages or motor copies. Predict the first plane from its recent
past and optionally the second plane. Compare to raw peaks at the same
site. Test an internal impulse on the second plane, including simultaneous
external impact. I expect the second plane to help reject outward waves.
This changes sensor access and latency, so keep distal results separate.

Development 11 again. A running maximum during fitting suppressed all
isolated unit taps. Recalibrate on a replay of development with fixed
weights. Two planes then passed adjacent taps but failed every nearby
internal impulse. Add unlabeled internal pulses during A and AB growth.
This passed the original panel on 11 with the resulting weights placed
in an ordinary body. Freeze now. Cross ordinary and pulse-exposed weights
with both physical histories. Add reverse, double-strength, directly
injected first-plane and offset challenges. Include last 72 tick training,
reset, swap and ablation controls. Count exact streams across 240 ticks.

After the held test (113 versus 73 exact of 121), add one explanatory
control. Would the same experience on a fully assembled 700-site mesh
starting at rest suffice? Predict a tie given the reset result. Keep
the original weights, test cases and scoring frozen and compare all old
records before accepting the additional column.

## Findings

Equal practice on the mature mesh tied growth event for event on all six
sets of continuations. Experience with internal disturbances mattered.
These trials give no evidence for a privileged developmental window.

On three pulse-exposed assemblies, 121 independent continuations per
assembly from the same join, the following counts include every tick.
The continuations are paired interventions, not 363 independent pupils.

| Reader | External hits of 264 | Extras | Exact of 363 |
|---|---:|---:|---:|
| Original late distal |228|39680|0|
| Distal history |240|21990|0|
| Distal history and habituation |48|10509|0|
| Single plane with internal practice |264|144|243|
| Two planes without internal practice |216|312|219|
| Two planes with internal practice |264|72|339|
| Same with ordinary weights transplanted |216|312|219|
| Same with second-plane weights zeroed |264|170|243|
| Same with history reset |264|72|339|
| Same practice on full mesh |264|72|339|

The distal experiment failed. Earlier motion includes external taps,
and habituation also damped new taps. The positive result uses different
sensory access. Neither surface reader saw the boundary itself.
Every exposed reader passed all ordinary and weak taps, one-tick pairs,
internal-only impulses at depths 2, 3 and 14, simultaneous and staggered
mixtures, reversed and doubled depth-2 impulses. All 24 failures came
from directly disturbing plane 1, three extras per trial. For example
at seed 211 compare internal2, mixed2 and alias in the saved records.
The benefit transferred to bodies grown without extra pulses, also
339/363 versus 219/363. Training on only the final 72 exposed ticks
scored 196/363 on exposed bodies. Cutting the second plane alone lost
all 24 internal2 and 24 adjacent cases. The original silent join alone
was easy near the surface even for raw reception.

## What was supplied

Mendel fixes the mesh, sensing geometry, plasticity settings and rates.
The physics process joins four 175-site Voice volumes in pairs and then
a ring assembly, preserving movement and spring load. A separate local
Node receiver gets displacement streams from the apparatus. It uses no
event times, site labels or evaluation feedback during fitting. The
distal arm starts with prior Chronos banks 101, 103 and 107 and adjusts
shared contacts by normalized least mean squares toward zero drive.
The surface arm starts from zero and uses shared recursive least squares
to forecast plane 1 from eight preceding samples on one or two planes.
The experimenter supplies optional unit impulses at depth 2 during A
and AB development, alongside the usual taps. Timing and active channels
vary with the seeded schedule. These are imposed internal disturbances,
not self-initiated movements. The exposed and ordinary bodies supply
matched test histories for all weight transplants.

An external replay of growth samples calibrates a fixed 55 percent
positive residual threshold relative to each reader's fitted maximum.
No test frames enter calibration. Surface readings are scored exactly
one tick after impact, distal at the earlier 64 +/- 2 convention.
Every above-threshold surface sample counts. Raw amplitude is a control
at the same deadline. The supplied linear predictor, readout, practice
and replay remain scaffolding on simulated tissue. No autonomous anatomy,
motor loop, hardware, language model in the loop or shelf promotion.
Next move the disturbance through the first plane and ask if another
observation can resolve source direction while preserving adjacent taps.

## Reproduce

    python -B -m pandora.embryo --held --out replay.json
    python -B -m unittest pandora.test_embryo pandora.test_chronos pandora.test_chronos_score pandora.test_chronos_worlds

Compare parsed replay.json to fusion/embryo/held.json. Omit --held for
development 11. Held seeds 211, 223, 227 each start with ordinary then
exposed conditions in separate blocks. Each mode restarts in a new
process in reverse trial order. All prior results matched after adding
the mature control. Sixteen tests and Pandora growth checks passed.
GPT assisted design and code. No independent replication.
