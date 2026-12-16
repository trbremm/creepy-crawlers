# When one response conceals two futures

[Prediction](../log/2026-12-16/0000-growth-pressure.md) · [Local mechanism](../docs/frankenbolt/pressure.mjs) · [Evidence](evidence.json) · [Fixed anatomy comparison](rival.json)

**Status** — Experimental trigger for the first molt. No change to the default organism. No physical commands.

## What came together

* [The carry head](../spawn/local/plastic-turing/carry/growth/README.md) could benefit from clearing alone. A full site is weak evidence that a new compartment would help.
* [The seams](../log/2026-12-15/0000-plastic-seams.md) preserved traces of a path even where the ending was similar. [The cold relay](../spawn/local/cold-relay-review/README.md) separated a stored difference from the conditions under which it can be read. Sample the neighbouring trace before the incoming pulse overwrites it.
* [Temporal tuning](../spawn/local/neuron-self-tuning/README.md) and [the atlas](../resonant-volume-handoff/ATLAS.md) suggest comparing different timescales and coordinates. Here an incoming excursion encounters the fading trace of an earlier one. This is a timing comparison. There are no explicit oscillators, complex modes or moiré grids in this test.
* [Question order](../spawn/local/question-relay-pilot/README.md), [context inheritance](../log/2026-12-16/0000-growing-context.md) and the curved-tree question suggest a split when context changes the next answer. A split can belong in the reader or the material. The same stored values with their index exchanged test which distinction the reader uses.
* The [first molt](../first-molt-gated/README.md) supplies a temporarily insulated triangle. The body provides consequences through lost mobility. The experiment asks when that triangle should appear. Nothing here establishes a thermodynamic or criticality law.

## What the trigger can see

Each original bond listens for an upward crossing of 45% of inherited contraction in its eligibility trace. On that crossing it records which adjacent traces exceed half their own slowly fading peak. During the next local decay to 40% it registers whether the rising mobility mismatch pulse exceeds 0.35. There is no block index, lamp level, brake bit, external reward or motor command at this interface.

For each neighbour, predict this consequence from all previous events and, separately, from events on the same side of the stored threshold. Both estimates start with one positive and one negative pseudocount. Add the pooled squared error minus the split squared error before updating either estimate. A gain of 3 with at least five observations on both sides permits one bud. Among simultaneous crossings the largest gain wins, with array order breaking exact ties. These thresholds, counters, competition and growth budget are supplied experimental scaffolds. The detector itself costs state for every adjacent pair. It is not a learned volumetric replacement for a developmental law.

## Experiment

The first 32 blocks use a 0.3 or 1.2 second bright interval ending in the same drop. Five ticks later the body may be braked. Test 16 new blocks with 0.4 or 1.1 second intervals, a different light range and frozen plasticity. The independent random condition uses draws with probability one half. The hidden condition gives both possible outcomes a 0.7 second interval. Identical counts are not imposed. The live T1 twin moves continuously under its original field. Lamp variation is externally imposed. Scoring uses simulator truth only after prediction.

| History | Grew on saturation | Grew on predictive gain |
|---|---:|---:|
| Brake after short interval | 9/16 | 16/16 |
| Brake after long interval | 3/16 | 16/16 |
| Independent brake | 7/16 | 0/16 |
| Hidden distinction | 9/16 | 0/16 |
| Always brake | 16/16 | 0/16 |

Seeds 901–916 were paired across conditions. Every predictive bud preceded saturation and gained retained strain. All selected bond 32 with neighbour 35 at encounter 15–17. The anatomy was fixed across seeds. Cutting the neighbouring signal or substituting the same bond gave zero growth in this test. No broader spatial uniqueness follows.

The [absolute-threshold pilot](pilot.json) gave 24/64 correct in each direction after timing changed. With fresh seeds the original threshold gave 242/512. Relative thresholds gave 512/512, measured by reading the chosen predictor before the brake. The same trials are paired across opposite conventions. A single interval timer could also solve this deliberately simple task.

**Decisive control** — With sprouting disabled, an observer using the same fitted split on existing tissue detected all 512 held-out drops with no extra detections, predicted 512 correctly, and fell to 0 when the two stored addresses were exchanged. This does not show that the original motor field used the distinction. The additional observer supplies the readout. The active branch receives ordinary local exchange and has no dedicated route for the winning neighbour's prediction. Both fixed and growing bodies travelled 11 cm before 19/121 short-linked brakes and 0/135 long-linked brakes. This is a displacement criterion, not a physical escape.

Treat this as a request to test a new connection. Before retaining a new site, compare a retuned seam, a temporary branch and a sham branch on later live outcomes, including prior skills and resource costs. Use cases near the limit of temporal discrimination and a task where the animal can change its outcome. Repeated failure without a readable distinction calls for a different observation or a longer reach.

## Reproduce

From the repository root with the same dependencies as the first molt, use a fresh output directory.

```sh
python -m pandora grow "Let's find a mechanism to trigger growth. Look back at all the theories we explored today" --body Frankenbolt --test pressure --out new-pressure
python -m pandora verify new-pressure
node pandora/pressure_rival.mjs
python -m unittest pandora.test_pressure pandora.test_shadow
```

The restart check restores an unfinished local trace in a separate Node process on a fixed sensory replay. It compares the eventual bud and complete detector and field digest. The main audit repeats the simulated lives with no model or hardware service.
