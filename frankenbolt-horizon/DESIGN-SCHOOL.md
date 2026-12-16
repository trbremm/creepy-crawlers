# Growing a design · Horizon 1

[School convention](../SCHOOLS.md#by-design) · [Prediction](../log/2026-12-16/0000-horizon-design.md) · [Parent problem](COMPOSITION.md) · [All candidates](design-school/lineage.json) · [Selected genome](design-school/genome.json) · [Fresh results](design-school/results.json) · [Angle challenge](angles.json)

**By design, experimental.** A procedure can itself become a shelf part. This first procedure varies how memory is retained, then grows tissue where two memories meet. The most useful change was letting the tissue learn relative to the force the ball feels. Whether this procedure transfers to other families remains open.

## A reusable design cycle

1. Save a failure and a capability worth protecting. Here the ball combines two effects on ordinary ground but loses accuracy on slippery ground.
2. Describe the smallest heritable edits. First vary material. Then offer additional structure at the failing connection. Keep an unmodified parent at each fork.
3. Give every sibling the same experiences. Record the supplied anatomy, the operation the volume must learn, and the simpler reference.
4. Reject any child that worsens the protected capability or fails to improve the target on development data. Among survivors select the lowest target error. Keep rejected children in the lineage.
5. Freeze the recipe. Grow fresh tissue in fresh worlds. Cut the new part, disturb its address and try to break the test itself.
6. Bring a lesson back to the designer. Here a compass split accidentally reused relative angles. Future schools should separate examples in the coordinates the proposed tissue can actually see. Keep the first score visible.

## Who supplied what

[Pandora](../pandora/design_school.py) evaluates recipes between lives. [Mendel](../mendel/design_school.py) enumerates and validates five material edits, then six junction edits. The genome supplies the contact geometry and choice of axes. [The live tissue](../volumes/design_school.py) supplies memory and the learned correction at the acceleration prediction port. Nothing reads a surface label at runtime. This is a timed, isolated prediction school using simulated T1 data. No autonomous anatomy search inside the animal, no claim of improved driving.

The parent has 1,024 local contacts and 48 projections. Two widths and per-write retention .985 become fine contacts with retention 1.0. Writes still change the material. The next edit adds 48 sites with five plastic coefficients each. It takes the latest sensed acceleration as an axis, expresses the command angle and prediction error in that frame, and updates local projections with constant, first and second angular harmonics. At recall the predicted correction rotates back. This entire coordinate operation is deliberate. No LLM produces a prediction.

Each fresh volume first receives six isolated experiences three times. Four lived combinations then teach the residual, using two opposite drift directions and both proposed actions. Four other combinations are scored at 100 ms. The parent lacks this additional learning port. Compare the matched fixed-frame junction to isolate the value of orientation. All arms use the same underlying twin samples. Training uses worlds 101–112 for selection. Each 201–212 test world starts with empty tissue and receives its own permitted experiences. Test seeds vary force orientation and warmup and reuse the motor lag range. Trials within a world are related.

| Fresh world RMSE in m/s² | Ordinary | Limited traction |
|---|---:|---:|
| Original | .01411 | .03192 |
| Change material only | .01020 | .02861 |
| Add relative correction | .00758 | .01367 |
| Cycle error addresses | .01305 | .03639 |
| Exact addition | < 1e−14 | .02391 |

The selected design improved on the original in every fresh world on both surfaces. Simple addition remains exact on ordinary ground. The shifted control binds the residuals to the wrong cues. [Replay predictions](design-school/predictions.json)

## Trying to break the split

With four cardinal drift directions and two orthogonal actions, a withheld direction can repeat a learned angle between action and drift. [Rotate only the two withheld directions by 45°](angles.py). Assert unchanged teaching examples and new relative angles before scoring. This is a diagnostic on the same worlds. No reselection.

| New relative angles | Ordinary | Limited traction |
|---|---:|---:|
| Original | .01504 | .03077 |
| Cut correction | .01122 | .02811 |
| Fixed axes, same size | .01031 | .02538 |
| Relative axes, first harmonic only plus constant | .00709 | .01284 |
| Frozen selection | .00668 | .01379 |
| Exact addition | < 1e−14 | .02445 |

The relative frame survives. The second harmonic has a mixed case. A second design cycle should price extra coefficients and test uneven angle spacing before selecting the order. The stronger claim that the procedure generalizes needs a different family.

## Replay

    python -m pandora verify frankenbolt-horizon/design-school
    python frankenbolt-horizon/angles.py

The main replay repeats selection, fresh twin trials and prediction checks. The base tissue reloads resting deformation and the junction checks its predictions on a fresh copy. The angle challenge uses the frozen recipe. No physical commands.
