## 2026-12-17 15:00 — Does a reminder retrieve a chord? (#608)

Before running from 06506e75. L204 suggests moving the index and
changing a stored value separately. Reuse the sight study's live
rings. They lack a return path. Add the same covariance contact
rule in both directions between all regions. No labels, target
partners, phase targets or supplied grouping at the plastic contacts.

Two scenes per world, three unrelated random patches per scene.
Cross both possible assignments of B and C independently to the
same two A patches. Only experience changes. Cue one A patch alone
from the same settled start. Can B and C reinstate the unseen pair?
Predict some pattern completion during contact but doubt restoration
of their relative rhythm after release. Demand joint recovery above
60% (chance 25%) in 4/6 geometries, beating no cue, cut and broken
co-occurrence by 20 points each. Look for B following a B-only
exchange while C stays right and vice versa.

Use separate isolated full-stimulation references solely to score.
Test local state during the cue and after it. Compare the three-ring
phase relation with every single and pair for the four possible hidden
combinations. Require the same recovery gate plus no subset above
35% for a strict chord after release. No claim from synchronization
alone. Keep failures and report what the geometry supplied.

After weak absolute retrieval on 191–196, L102 suggests testing
passage before blaming storage. On fresh 201–206, predict the
change between A reminders will point toward the matching change
in B and C templates more often at the contacts than in the ring
states. Compare paired changes with mixed exposures, an unfamiliar
reminder and severed links. Require at least 60% both right and 20
points over each control during contact on 4/6. This is a two-query
diagnostic with a supplied comparison, never a single-query success.

The paired changes were unexpectedly perfect in 201–206 during
reminders. Before 211–216, ask whether one reminder suffices relative
to the immediately preceding dark activity. Keep contacts engaged for
32 ticks before access. Predict a smaller effect than using the exact
counterfactual blank trajectory. Same 60% and 20-point gate during
access. Evaluate missing-patch direction from local state changes,
not absolute states. This remains an offline measurement.

### A reminder changes the other two rings. The phase test failed.

The original prediction of reliable pattern completion was too
optimistic. On 191–196 the absolute states identified both missing
patches 30.3% during a reminder and 24.6% after it. Chance for a
uniform independent guess is 25%. The phase relation after release
scored 25.8%. On 201–206 the same three scores were 31.5%, 25.0%
and 25.7%. No geometry met the strict chord criterion.

Yet on 201–206, when comparing both A reminders from identical
stored states, changes at the incoming contacts and in the local
states pointed toward both correct patches every time during the cue.
The expected advantage at the contacts failed. For the state comparison,
mixed exposures scored 19.3%, unfamiliar reminders 43.0%, cut 25%.
Mixed reached 96.9% on 202. One exposure order is shared within a
geometry, and a random permutation can preserve associations.
Five of six met the paired gate. This two-query test led to the
following new single-query experiment.

### One reminder, using the preceding dark activity

On 211–216 keep the learned contacts active through 32 preceding
dark ticks. Compare the mean state in the last 16 of those ticks
with the mean in the last 16 of the cue. For each hidden region,
score which of its two isolated full-input templates lies in the
direction of that change. Concretely, take the sign of the dot product
with the difference between the two templates. Both signs must be
right. Zero earns half per region. The templates are only in the scorer.

| History or intervention | Both changes correct during cue | After release |
|---|---:|---:|
| Familiar reminder | 89.58% | 39.32% |
| Unfamiliar reminder | 35.42% | 32.16% |
| No reminder | 34.11% | 31.90% |
| Cut contacts | 25.00% | 25.00% |
| Mixed exposures | 14.71% | 24.22% |

All six cleared the single-query gate during contact. A separate
counterfactual baseline using the exact same future without the cue
reached 98.70%. Absolute states reached 31.38% during the cue.
The phase relation reached 25.94% after release. The control values
matter because the two hidden answers can be correlated even without
a cue. This is a lead for associative access in changes from baseline.
The change is readable in B and C separately. No evidence here of a
distinction requiring all three phases or of an autonomous reader.

### Did the index follow the memory?

Replaying the same 211–216 cases, require both missing identities
correct on both sides of each intervention. Switching the cue at
fixed stored state passed 306/384 comparisons. Holding the cue fixed
and exchanging only B's association during development passed 310/384
(B switches, C stays correct). Exchanging C passed 334/384. These
are paired comparisons sharing cases, not independent samples.
The intervention changes training experience, not a single synapse.

### Reproduce

    python -m mozart access --out first
    python -m mozart access --out fresh --seeds 201 202 203 204 205 206
    python -m mozart access --baseline --out prior --seeds 211 212 213 214 215 216
    python -m unittest pandora.test_mozart_access pandora.test_mozart_sight pandora.test_mozart_chord pandora.test_mozart

[Rule](../../volumes/reminder.py), [experiment](../../pandora/mozart_access.py),
[first](../../mozart/access/access.json), [paired](../../mozart/access/fresh/access.json)
and [prior](../../mozart/access/prior/access.json). CPU Torch 2.6.0,
NumPy 2.5.4. The first run predates extra diagnostic fields. Rerunning
adds them. Each seed has 16 worlds, four assignments of B and C to
A, two reminders, 128 cases. Two random balanced 16-site contrast
patches per region. Repeat both scenes twelve times each in shuffled
order, 24 ticks on and 12 dark. Mixed independently permutes B and C.
Novel rotates cue sources across worlds. No association labels,
stored examples or phase targets in the volume. The environment
supplies simultaneous experience and fixed exposure timing.

The three seven-slice wave_invert_field_s2 rings use seeds offset by
1000, 2000, 3000. Add local input to slice four. Supply every cross-ring
contact there with the same exponentially smoothed product of deviations
from local running means, divided by 16. Rates .005 for links and .02
for means. Verify a restored learning step. Preserve only contacts and
means across the reset to a common warmed state. Freeze during access.
A sees its entire patch for 32 ticks. Neither B nor C gets external
input. Then 32 dark ticks. The old phase observer uses A − 2B + C
at period 16, nearest full-scene complex template, ties split. This
tests one specific chord. Timing, starting phase, two choices per
region and supplied all-to-all connectivity limit the inference.
Next test variable waits and an internal baseline before crediting
autonomous access. Independent verification pending.
