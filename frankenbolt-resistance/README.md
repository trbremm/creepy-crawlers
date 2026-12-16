# Same history, same behaviour, until a threshold

[Prediction](../log/2026-12-16/0000-resistance-births.md) · [Request and genome](request.json) · [Results](summary.json) · [All births](births.jsonl)

## Matched thousand

Pandora ran Mendel's validated [resistance genome](../mendel/resistance.py) on the T1 ring worker with the [local material rule](../volumes/resistance.mjs). No LLM made decisions. This offline experiment left the live robot and its checkpoints alone.

Each of 107 seams starts at resistance 0.10. Each sample it relaxes toward 0.10 over 30 s, then softens exponentially toward 0.04 in proportion to absolute filtered differential load (2 s at load 0.10). A switch moves resistance halfway toward 0.18. The two polarities follow the same law. No additional noise, selection or individual parameters.

Matched the [prior 1,000 birth hashes](../frankenbolt-seams/README.md). Two seconds quiet, four seconds at 5 cm/s, 20 s quiet, 10 Hz. Each birth branches into two opposite exposures and a quiet control. Four axes receive 250 births each. The 260-command sequences include motor speed and rounded heading while moving. We also checked unrounded headings at five probe times.

- All 1,000 began at 323°. No quiet copy switched. Across the eight directions the final commands were 166°, 232°, 277°, 319°, 350°, 40°, 100° and 138° respectively, in 45° exposure increments starting at zero.
- Each identical-history group had exactly one command sequence and one polarity map. The largest unrounded within-group spread across probes was below 0.000000003°. No within-group pair passed the prediction's 10° criterion.
- Opposite histories separated by a median 176.59° after 20 seconds, versus 175.62° previously. Copying signs alone to cleared brains gave 177.14°. The 1,000 quiet copies retained small individual resistance differences up to 4.06 × 10⁻⁸.
- Two free births, IDs 0 and 999, issued identical commands throughout 15 seconds of simulated rolling, each flipping 68 times. Quiet itself changes resistance. The ring port has a presence signal even at zero velocity. Disconnecting it in a quiet control left resistance near 0.10 instead of a range of 0.0603–0.1000. [Twin check](free-summary.json)

## Rewriting

[Interventions](controls.json) compared eight matched imposed histories to the original worker. Locking resistance to 0.10 reproduced the prior full intents and states. Four separate mid-exposure restarts matched exactly. Reversing exposure after the quiet period now shifted sign-only headings by 7.5–171.0°. The largest change followed 180° then 0°, turning 349° to 178°. The opposite order shifted 18.3°. Two matched seeds replicated this result at ±1% rewrite speed. Resetting resistance just before the second exposure still gave a large turn, so the exact resistance pattern alone cannot explain the reversal. [Order controls](order.json)

## Exploratory threshold test

After seeing convergence we deliberately sought the onset of a switch. On an independent zero-bend reference we tuned one second of positive X motion followed by four seconds of quiet to the first observed switch near 4.5402501 mm/s. This is a numerical sensitivity test. Precision at that scale cannot be assumed on hardware.

Only the resistance arrays of the 1,000 quiet copies were transplanted into identical reference states. With that one common input, 481 flipped bond index 35 and 519 stayed unchanged. Retesting four from each side with 20 seconds of quiet gave 321° versus 324° and reproduced the short command sequences. At 1% less all eight stayed unchanged, at 1% more all eight flipped. Local bisections on componentwise low and high resistance envelopes crossed about 1.09 × 10⁻⁹ m/s apart. [Threshold check](edge.json) · [Individual outcomes](edge-rows.json)

One example per outcome drove a rolling twin for 15 s after the longer quiet period. They finished 14.16 mm apart. Changing only seam 35 in a duplicate of the first state reproduced the same endpoint separation. Restoring that sign in the other original while keeping all its other state still left 11.39 mm separation. One sign suffices here, and other residual state matters. This is a fragile split below the declared criterion. [Rolling comparison](release.json)

## Reproduce from the repository root

~~~powershell
$goal = (Get-Content -Raw frankenbolt-resistance/request.json | ConvertFrom-Json).request
python -m pandora grow "$goal" --body Frankenbolt --test resistance --out resistance-new
python -m pandora verify resistance-new
python -m pandora.resistance_controls resistance-new
python -m pandora.resistance_order resistance-new
python -m pandora.resistance_edge resistance-new
~~~

Verification checks all starting hashes and summaries, then reruns six births exactly. The three follow-up commands test independent components of the claim.
