> Local edition, 15 December 2026. Outside paths are plain citations. Administrative footer omitted where applicable.

# Can a volume remember by changing shape?

Plan for T1 · 14 December 2026 · [A–Z](PIPELINE.md) · [Body](T1_BODY.md) · [Acceptance](CREATURES.md)

> Create a plan to introduce hormones and neurotransmitters into Pandora’s volumetric brain, using T1 as the first experiment. I would also love for that to connect all the way down to the volumes. Maybe with plastic and elastic deformation? Neurotransmitters could modulate that

## Prediction before building

The [first isolated experiment](../log/2026-12-14/t1-strain.md) now runs
on the local T1 sessions 12–18 with NumPy. Use a fresh directory for growth.
The checked-in geometry companion can be rebuilt with PyTorch using
`python -B -m volumes.export_material`. The replay itself uses no model.

~~~powershell
python -B -m pandora grow "Implement the proposed plan, starting with one deformable volume, one local neurotransmitter and one delayed modulatory pulse, using T1 as the first experiment. Consider lessons from the seams to choose how to deform" --test strain --out spawn/local/t1-strain-new
python -B -m pandora verify spawn/local/t1-strain-new
python -B -m unittest pandora.test_strain
~~~

Let a roll leave a temporary strain in active tissue. If unexpected feedback
arrives while that strain remains, let a fraction of it change the tissue's
rest shape. An identical later input should then travel differently.
I expect an isolated disturbance to fade and a repeatable change to outlast
the fast signals. A simpler fading link might do equally well.

The first T1 screen (original reference `../log/2026-12-14/pandora-first-pipeline.md`) had a
particularly useful failure. Its 14-tick memory gave 3–6 mm mean absolute
error under similar conditions and 78–82 mm with swapped outcomes. The
next question is how quickly a prediction can recover **after** evidence
changes. An unforeseeable first reversal is a surprise to measure separately.

## A–L · Find the smallest missing operation

Pandora keeps the original brief, exploration as the want and predicting
travel as the first job. The hive may translate the question and build
measurement tools offline. Preserve separate gaps for local release,
physical deformation, prediction discrepancy, slow modulation and intent.
Issue the first work order for geometry export and a receiver test.

1. CloudStrip (original reference `../library/fieldpart.py`) already builds a cloud and computes
   coupling from separation, axial orientation, receiver coefficients and
   sender density. The exporter (original reference `../fly/export_field.py`) drops the geometry.
   Add a versioned companion export from the same sample with stable IDs,
   original XYZ, boundary masks, density, B/G coefficients, radial bases,
   reach and candidate pairs, including neighbours initially outside reach.
   Reproduce the original sparse matrix at export precision before moving
   anything. Keep the existing board and its receipt intact.
2. Extend [the compiler](../volumes/field_board.py) and [live runner](../volumes/portable.py)
   behind an opt-in kernel. Give each instance its own material state.
   Pin sensory and readout coordinates. Recompute affected couplings with
   the original distance and axial rule before the next neural update.
   Hold the readout fixed. First move a single interior point, observe the
   receiving cell, restore it, then repeat with coupling recomputation off.
3. Use the existing plastic links (original reference `../neurons/plastic.py`) as a simpler
   comparison. Their own traffic writes a fading trace. Adapt and test
   the signed field interface before crediting transfer from the touch ring.
   The capsule experiment (original reference `../log/2026-12-11/1000-capsules-deform-in-live-feeding-while.md`)
   suggests a useful shear test. Its body mechanics have no brain qualification.

## M–S · Grow the material

These are engineering analogues inspired by [eligibility traces](https://pmc.ncbi.nlm.nih.gov/articles/PMC6079224/)
and [modulation of consolidation](https://pubmed.ncbi.nlm.nih.gov/12183206/).
The deformation hypothesis is specific to this experiment.

| State | Where it lives | What it can change |
|---|---|---|
| Fast transmitter | Released by active cells, spreads over nearby points, clears rapidly | Local receptor response changes reversible contractile force |
| Elastic strain | Current spacing relative to local resting lengths | Temporarily changes propagation and can itself serve as the eligibility trace |
| Local modulator | Released by live field activity when expected and sensed travel diverge | Lowers the yield threshold only near receptive, strained links |
| Slow hormone | A bounded, slowly clearing pool shared across volumes, fed by sustained release | Adjusts sensitivity to local modulation across the individual |
| Plastic strain | Resting lengths of material neighbours | Retains a change after force and chemistry decay |

Start with a fixed, sparse, symmetric mechanical neighbourhood. Neural
couplings remain directional. On each substep, read the previous state,
update concentration by local release, conservative exchange and decay,
then solve damped spring motion under bounded equal and opposite active
forces. Use actual elapsed time with stable substeps. A missing sample
supplies no fresh activity. Compute signed strain from current and resting
lengths. Where strain exceeds yield, move rest length a bounded fraction
toward current length. Bound cumulative change against the original shape.
With zero local release, disable writing even at maximum hormone level.
Let elastic relaxation supply the first fading tag. Add a separate trace
only if delayed feedback demonstrably arrives too late.

Test no-force equilibrium, return after release, persistent rest change,
rigid translation and rotation with the local axis, timestep refinement,
concentration bounds, point collapse and long-run drift. On instability
stop the trial and retain the failing state. Never silently reset a learner.

Mendel varies one property at a time in a versioned experimental genome.
Encode material neighbourhood, stiffness, damping, release and receptor
maps, diffusion, clearance, yield and limits. Keep learned shape in the
individual checkpoint. Validate bounds and units, reject unknown fields
and policies, flip each field, compile and read back its effect. Use the
project language judge and applicable CUE checks before admission.

## T–U · T1 in the twin

1. **Can timing select a memory?** Replay the same delivered roll twice
   from cloned state. In an isolated material test inject an equal pulse
   during strain, after relaxation, or at a distant site. After washout
   give the same probe. Measure rest shape, receiving activity and forecast.
   External pulses qualify only the material. Sweep delay to measure the
   effective memory window. Keep the first surprising trace.
2. **Can the brain supply the pulse?** Use the T1 twin and measured packet
   timing. Provide time, delivered direction and locator increments through
   declared ports. A live field predicts travel before the outcome, then
   compares it to sensed travel and drives release. Test opposite errors
   of equal size. The direction of correction must come from local activity
   or a signed discrepancy path. An unsigned hormone alone cannot specify it.
   If missing, stop at that port. Keep labels, friction and scoring private.
3. **Which changes deserve persistence?** Begin with matched rolls. Give
   one twin a single weak roll and the other a lasting loss of traction.
   Their first unexpected histories must be identical. Repeat, pause until
   fast signals clear, probe again, then restore traction. Interleave an
   unaffected direction, waits, shoves, blocked rolls and vetoes. Preserve
   raw outputs on waits without a repeat query. A veto and wait with identical
   packets remain ambiguous until live pre-veto intent is available (Need 11).
4. **Does each layer earn its place?** Compare frozen 14-tick parent,
   fading link, elastic only, plastic with fixed yield, locally modulated
   plasticity and finally the shared hormone. Include a candidate without
   the delay buffer. Match training budget, input histories and seeds.
   Freeze school parameters before testing. Cut diffusion, shuffle release
   timing at equal dose, exchange receptors, restore original rest lengths
   and freeze coupling separately. Restore each saved state and replay.
   Test the hormone by varying prior activity in a second volume while
   holding the local strain and pulse fixed. Block only its receptors.

## V–Z · Decide what survives

Proposed screen to freeze before examining fresh data. Use three field
seeds, 24 new matched episodes per seed, separate development worlds and
at most two candidate revisions per stage. Preserve the earlier 20/24
free versus blocked ordering per seed at a 5 mm margin. Seek at least
10% lower mean absolute error over repeats two through five after a lasting
change versus the best simpler control per seed. Allow at most 5% worse
error on stable and unaffected probes. Report raw mm, paired differences,
recovery after the isolated disturbance, runtime and memory cost.
Drop any layer that adds no reproducible benefit. Keep an interesting
material effect even if it fails the behavioural screen.

Checkpoint neural activity, delays, concentrations, coordinates, velocities,
rest lengths, clock and random state. Require exact same-runtime continuation
through further learning after a cold restart with the hive disconnected.
Then clear all transient state and retain only rest lengths, equilibrate
and probe. Exchange learned rest shapes between matched individuals.
If the effect follows the shape and disappears with frozen coupling,
there is causal evidence for geometric memory.

Replay sessions 12–18 for timing and range only. After the isolated school,
require a closed-loop twin where the volume owns the first choice, wait,
prediction, learning, intent and detection of gaps. Log evaluator findings
separately. Pandora stores failed ports in Needs with a reproduction and
retest. Keep the previous individual available for rollback. A future
physical trial starts with passive observation under separate approval.
Retain the original BOLT timing hold. No motor release follows from this plan.
