# Quill in Ink Critters

Prediction before arena trials. Per-bug recurrent competition should reduce
rapid reversals without costing meals or escapes. Reject a default change
if the spider catches more bugs. Compare identical starts with Classic and
cut the return from the outcome cells. Count food, spider deaths and switches.
Check a cold restart and a threat arriving during an established choice.

Lookup and reuse. No exact Ink Critters grow route. Reuse the shelf EffortCell
strip already loaded for the body (JS versus Python max error 9.71e-6).
The existing map, backing reflex, target detector and trained steering remain
supplied. A change in the winner does not prove a new motor skill.

## First comparison

Run python argiope/quill_trial.py with Playwright and local Chrome (159 here).
See [per-start counts](../../results/2026-12-18/1901-quill-results.json). Seeded starts 11, 23 and 37
matched eight bodies and their initial positions. Later random draws may
diverge. Each run advances the live arena 1000 steps at 50 Hz with rendering
and frame-based practice suspended. Count changes of the dispatched skill,
including the end of a run of five ticks or less as brief. Backing counts as
avoid. A meal is an increment of eaten or caches. No cold or hunger deaths.

| Brain | Changes | Brief | Meals | Spider deaths | Pit deaths |
|---|---:|---:|---:|---:|---:|
| Classic | 1088 | 814 | 39 | 2 | 1 |
| Quill | 285 | 61 | 44 | 2 | 1 |
| Quill without outcome feedback | 256 | 30 | 39 | 2 | 1 |

The meal difference versus the cut came entirely from seed 37. Quill lost a
bug to a pit there, while Classic and the cut lost one on 23. Fewer brief
choices persisted under the cut. Gains and temporal integration both changed
versus Classic. No isolated claim for either. Keep Quill selectable by default
for this toy. No general survival or learning advantage established.

## Mechanism and controls

Pandora grow with --body InkCritters --test ink_critters and a fresh --out
folder emits a Mendel-checked frozen card. Verify with python -m pandora verify
on that folder. Each regular bug runs 22 EffortCell strips at seed 1 and 1x,
1056 recurrent values, with one extra drive step on first sensation. Supplied
sensory scaling and availability feed eleven drives. A second strip per port
integrates sensory changes credited to the preceding winner. Cutting its
return changed one of 60 probe choices. This is transient feedback. No weights
are trained online. Silencing all drive readouts leaves no selection. A fresh
copy restored from serialized fields, last port and previous senses matched
all 70 continuation states. A threat won immediately at birth but took seven
ticks after established avoidance. This checks brain state, not a saved world.

Classic retains its existing priority rules. The three dedicated volume bugs
bypass this selector. Existing sensor construction, map, trip planner, tap
targets, back-off timing, motor skills and body reflexes still contribute.
This is a hybrid toy retrofit. No full volumetric creature qualification.
Next compare new starts against the feedback cut and an instantaneous matched
gain control, with surprise threats at controlled distances.
