# Which shape fits a question?

[Prediction](../log/2026-12-16/2111-aster-atlas.md) · [Request](request.json) · [Genome](genome.json) · [Tissue](../volumes/aster_atlas.mjs) · [Twin comparison](../pandora/aster_atlas.mjs) · [Frozen sites](held.json) · [Means](results.json) · [Path samples](trials.json) · [Replay controls](../docs/bolt/recall.html#atlas)

## What happened

The same returning traces produced different choices for benefit and magnitude in 829 of 856 paired sites. In 501 the benefit reader stayed with the mean while magnitude chained two maps. In world 1902, seam zero trained on 31 returns. Benefit chose circle then product. Magnitude chose product then circle. These are learned preferences. Their predictive value is much less convincing.

| Question | Two steps | Mean chosen | Local error | Roots only | 12 independent | Mean error | Hindsight |
|---|---:|---:|---:|---:|---:|---:|---:|
| Motion | 822 | 8 | .09268 | .09661 | .09944 | .08537 | .07631 |
| Benefit | 187 | 665 | .08107 | .08022 | .08049 | .08012 | .07809 |
| Magnitude | 642 | 7 | .05926 | .05860 | .05995 | .05425 | .05209 |

Nine of twelve routes are compositions, so a high count alone is weak evidence. Motion beat each competing bank in 5/8 worlds. Replacing the chosen motion address with the benefit address even reduced mean error to .08762. This swap often silences the additional response. Signed benefit lost to roots only in 7/8 worlds. A reader that sees the answers can find improvements, which may include chance fits.

In world 1901 the first seam expressed plane then circle on packet index 11. One step later the commanded headings were 5°, 14° and 13° for recursive, roots only and independent. This traces a collective effect without assigning it to one seam. Across 1,440 identical packets the recursive commands differed from the two alternatives 1,323 and 1,314 times.

In live twins mean longest stalls were .738, 1.238 and 1.388 seconds respectively. The recursive sibling shortened six of eight against roots only and four of eight against independent with one tie. World 1902 accounts for 2.7 of the 4 seconds saved against roots only. Total stalled time averaged 4.30, 4.525 and 4.638 seconds. Live forecast RMSE worsened to .06177 from .04598 and .05067 on different trajectories. On matched packets all three were within .00011. These eight worlds at one density and one initial projection seed support a lead only. Try a shuffled choice matched for silence and depth before attributing shorter stalls to the right question finding its space.

## What Aster could change

Mendel fixes three operations and a depth of two. Starting with the same four seeded projections of the [chart experiment's](../frankenbolt-aster-chart/README.md) sixteen inputs, each site can combine signals on an affine plane, wrap pairs onto circles or multiply pairs. Each operation produces a unit vector of length four. Every first result also feeds all three operations again, including itself. These are supplied feature maps. Experience changes the connection to the output and the four weights on every route. The maps themselves stay fixed. Equal norms control total excitation, leaving unequal sensitivity and correlations possible.

At each seam, each question owns twelve readers and a moving mean. Before updating, each reader accumulates its squared error advantage over that mean with retention 0.97. After ten observations the strongest positive balance supplies the next response. If none qualifies the mean wins and the extra push is zero. Ties among positive balances use construction order. Weights move by the current residual times the feature and learning rate. No winner receives a label. All routes continue learning even while silent.

The three supplied targets are a bounded local velocity residual, the signed reduction in squared error from retaining all returning memories together, and its absolute size. Only returns train the last two. The motion response and signed response scaled by the local returning signal deform the next bend through the oriented seam. Magnitude is an observer. The moving mean is shared across routes within each question. Only deviations push tissue. The simulation, signal taps, jobs and scoring were supplied. No model or evaluator chooses a route or motor command.

## What counts as evidence

Eight twin worlds, seeds 1901–1908. Each runs three separate 180-step lives with feedback at 10 Hz. The roots-only sibling can select only the three first maps. The independent sibling replaces each second input with four fresh projections of the raw sensation, retaining twelve choices. All start with the same intent. For command comparisons both siblings also receive the recursive life’s packets. The saved commands refer to these matched packets. Travel, stalls and paths refer to separate rolling lives.

Freeze at step 90 and score on the recursive life's remaining packets. Reconstruct the roots-only and independent readers on exactly its training packets. Check the roots-only weights against all twelve live readers. Swap the chosen address with the next job cyclically or the site 37 away, retaining each recipient's own weights. Include the earlier mixed body and internal reader. The oracle takes the lowest test error per site after seeing the answers. It only measures opportunity. Average samples within site, sites within world, worlds equally. The eight worlds are the units of comparison. The memory effects are local counterfactuals for one prediction, not total consequences of forgetting.

## Reproduce from the repository root

```powershell
python -m pandora grow "Let's do that. Let different geometries compete and compose recursively inside Aster's tissue, so each question can discover for itself which space it belongs in. Run it in the twin." --body Frankenbolt --test aster_atlas --out frankenbolt-aster-atlas-fresh
python -m pandora verify frankenbolt-aster-atlas
python -m unittest pandora.test_aster_atlas
python frankenbolt-aster-atlas/inspect_results.py
```

The last command rebuilds the lab data. [First life](life1901.json) records commands, pressure and the first seam's active addresses before each update. Minus one is the mean. Addresses 0, 4 and 8 are plane, circle and product respectively. The next three addresses apply plane, circle and product again to that parent. Empty entries mean no update. Restart reconstructs the second half from a serialized midpoint in another offline process and compares the full end state and responses by hash. A first launch aborted because the control name flat collided with a parent intervention. The completed study uses rootsOnly.
