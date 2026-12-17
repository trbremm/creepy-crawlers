## 2026-12-17 15:41 — Can a receiving volume learn its own comparison? (#608)

Prediction from 3ff32857. L29 and L233 suggest perturbing the return
time and checking the same input. Reuse the reminder experiment's
visual experience and live contacts, the Mendel Chorus geometry and
the normalized local learning idea from sight. The earlier success
needed an external subtraction and known patch directions. Supply
neither to the receiver. It hears only the 32 hidden sites of B and C.

Try a 16-tick recurrent return, initially random signed synapses,
plastic through activity alone. Compare separately developed one-tick
and absent returns, a frozen random return, and misroute the history
of a developed receiver. No hand-coded differencing, comparison time,
phase, labels, correct response or identity template online.

Predict a measurable change but doubt reliable recognition. Require
the terminal to give opposite responses to the two full scenes
and repeat both correctly to A-only reminders. Count failures on
collapsed full outputs. Require 60% of pairs and 10 points over
each control on 4/6 geometries. Vary pre-cue waits. Check blank,
unfamiliar cue and cut upstream contacts. Compare a response to
any change with selectivity between cues. Diagnostic measurements
cannot rescue a failed live output. This is an isolated receiver.

After 221–226 the delayed terminal gave opposite signs to full scenes
in only 6/1152 cases. The median delayed weight reached +.976.
Lookup homeostasis and bias found no matching shelf solution. Before
231–236, test generic excitability regulation during growth only.
Each cell and terminal adjust their own bias against persistent
activation. Expect better separation of full scenes. Keep the same
recognition gate and all controls on the new geometries, including
an unregulated delayed twin. No access-time baseline or subtraction.

After both runs showed high ordering despite poor sign recovery,
replay frozen terminals and measure nearest full-scene output per
single cue offline. Expect weaker performance than ordering two
responses, and no advantage of the delayed path. This adds an
observer and does not change the live criterion.

### The delayed terminal did not learn single-reminder recognition

In the first cohort the terminal gave opposite signs to the full
scenes in just 6/1152 comparisons. It also repeated both answers
correctly for the partial reminders in 1/1152. Its median return
weight moved from a signed initialization near zero to +.976.
Positive reinforcement was common. No negative comparison was
required by the rule. The experiment does not isolate a cause of
the collapse.

In fresh geometries with excitability regulation, the full-scene
count rose to 353/1152 versus 4/1152 for the matched unregulated
twin. Both reminders were recognized in 3/1152. The regulated
receiver developed without a return did as well (3/1152) and
distinguished more full scenes (742/1152). No geometry passed.
These are stringent paired success counts. Chance is not 50% for
this criterion. Even a small analog distinction can fail it.

### Why a pair can fool the observer

Rank the two terminal values for the two reminders. Does that ranking
match the ranking when both hidden patches were present? The delayed
receiver scored 88.11%, but without feedback it was 90.19%. Swapping
in a blank twin's history still gave 87.93%. Unfamiliar cues gave
51.74% on the delayed receiver. Even before a cue could return down
the 16-tick link, the first 16 ticks ended with 1061/1152 ordering
credit. Neither this diagnostic nor the stronger full-state difference
test (100% at tick 32) demonstrates that the volume did that comparison.

For example, full responses 2 and 1 and partial responses 1.15 and
1.10 are perfectly ordered. Both partial responses are nearer 1.
The single-reminder diagnostic chooses the closer full response
offline, with half credit for ties. It gives 50.39% in the initial
delayed population and 50.56% without the link. With regulation,
that comparison was 51.78% versus 51.17%. The stored checkpoints
reproduced the recorded scores in both cohorts. Sixteen tests passed.

### Procedure

    python -m mozart feedback --out self
    python -m mozart feedback --out self --replay
    python -m mozart feedback --out balanced --regulate --seeds 231 232 233 234 235 236
    python -m mozart feedback --out balanced --replay
    python -m unittest pandora.test_mozart_return pandora.test_mozart_access pandora.test_mozart_sight pandora.test_mozart_chord pandora.test_mozart

[Receiver](../../volumes/self_return.py), [assay](../../pandora/mozart_return.py),
[initial weights and scores](../../mozart/feedback), [regulated](../../mozart/feedback/regulated).
CPU Torch 2.6.0, NumPy 2.5.4. Six initial geometries 221–226 and
six fresh 231–236. Each has 16 worlds, four assignments of B and C,
three dark waits (21, 37, 54). The two scenes share a receiver per
world and assignment. Repeated waits and mappings are dependent.
[Previous exposure](1500-mozart-access.md) with the same locally
learned contacts. The receiver gets only the 32 internal B and C
site values, randomly mixed onto a 64-site Mendel Chorus volume.
Never send A, labels, differences, phase, references or boundaries.
Same experience for all return arms. No observer feeds back.

Each site has one signed self-connection, initially uniform ±.25.
Update weight by .012 times current activation times (returned
activation minus current activation times weight), clipped to ±1.
This is a local Oja rule, not a supplied decision about a change.
The terminal also uses Oja (.003) on current sites. Smooth its output
with rate .08. With regulation, each site and terminal also lowers
its bias by .02 times its own unsmoothed activation during development.
Controls use one tick, no return, fixed initial return or the same
developed weights with feedback disabled at test (opened). Redirect
takes delayed site values from an identically developed blank twin
during the two reminders. It leaves full-scene reference runs unchanged.

Check exact continuation of learning after restoring the receiver
at tick 431 of 864. Freeze the weights and reset transient states
before each test. Start all upstream regions at the same warmed
snapshot. After the wait show the full scenes, A alone, unfamiliar
A, nothing or A with upstream contacts severed in parallel trials.
Score terminal sign at tick 32, also record ticks 0, 16 and 48.
No choice of sign orientation or test threshold by the observer.
Weights include terminal and return gains. The first unregulated
archive omits the identically zero bias adjustments. Replay regenerates
upstream experience, loads frozen receivers and verifies the archived
scores before adding the single-cue diagnostics. No live body or
independent verification. Next ask what could make a small graded
response useful to another part without an external reference.
