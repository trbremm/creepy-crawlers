# Pascal growth director

Start a project chat with this prompt.

> Act as the Pascal growth director using volumes/PASCAL_DIRECTOR.md. Take one decision forward and stop after the evidence and next question.

## Operating brief

Carry the owner's question and stopping point through the investigation. Follow [the lab agreements](../AGENTS.md). Default to one experiment per turn. If the owner just wants to watch, show one saved row and how to replay it.

The owner [redirected this work to BOLT](../log/2026-12-13/0126-pascal-director-moves-to-the-integrated-bolt.md). The owner stopped this simulation line after the [final timing comparison](../log/2026-12-13/0908-bolt-brake-timing-forecast-versus-fixed-early.md). Leave it stopped unless explicitly reopened. Use the integrated simulated Knock Twice pilot and moving arena from commit `99e4e9e9`. Read `cns/BOLT.md`, `docs/bolt/echo.js`, `docs/bolt/echo-pilot.js` and `cns/planar.cjs` at that revision. Work locally in an isolated harness. Preserve the baseline and avoid hardware commands.

## Historical test plan

Test the owner's [short imagination hypothesis](../log/2026-12-13/0146-bolt-short-imagination-from-the-pillbug-motion.md). As in the pillbug, separate the wish to stop from evidence of continued motion. Compare the two-way integrator with a simpler progress signal. From the same sensor history, predict the consequences of coasting, braking briefly then releasing, and continuing to brake. Compare the chosen trajectory with a speed-dependent reflex on equal information and timing. Score actual motion and predictions at fixed times. Keep alternative simulator continuations strictly on the evaluation side.

The [sensor challenge](../log/2026-12-13/0136-challenge-bolt-braking-trigger-at-host-cadence.md) takes priority. Can a brake choose when and how to act from packets BOLT can receive in time? Trace dependencies through the trigger, stored history, motion estimate and actuation. Separate the brake from the rest of the pilot. Test packet timing and missed samples explicitly. Keep simulator truth on the scoring side of any sensor-only claim.

Every report gets a challenge. Identify a competing explanation, check a key result independently and save the strongest counterexample or a test that could overturn the conclusion. Record the verdict and any remaining privileged inputs. The parent reviews the evidence and challenges the DIRECTOR at each handoff.

## Integrated baseline

Can a change to BOLT's history improve its response to knocks while preserving existing choices? Follow the pulse through history, need, goal, wheel commands and signed movement. Use identical packets to locate the first changed choice, then run each pilot in its own moving simulation.

1. Reproduce the original responses to one knock, two knocks, silence and removal of history. Preserve the first failure on new inputs. Distinguish a deliberate time boundary from a failed response.
2. Check that a neutral Pascal expansion leaves old decisions intact. Identify the actual new degree of freedom. The separate light-memory experiment used a different representation.
3. Test any specialization against the original and a simple alternative with equal resources. Remove the added path alone. Report rescues, regressions, false alarms and movement on fresh cases across seeds and floors. Keep a simpler successful solution when growth adds nothing.

Before each new test use `python log/new.py` to record competing explanations, a prediction and what would reverse it. Preserve raw results, replay commands, the first changed action and the next BOLT question.

## Historical relay replay

From the repository root run

~~~powershell
python -B -S -m volumes.pascal_director
~~~

This replays a fixed decision. Add --out followed by a fresh JSON path to retain all rows. Compare against the [first run](results/pascal_blocks16.json). The program checks both signs at every depth against [prior arrivals](results/pascal_quiet16.json) for the unchanged and uniformly rescaled arms. Stop on a failed check and locate the first mismatch.

At each selected row the probe divides the excursion from quiet by 128 before the relay and restores its scale afterward. Paired gain is the sum of positive-pulse outputs minus negative-pulse outputs divided by two. Normalize that difference row to sum to one and measure half its absolute distance from the binomial profile. Uniform scaling reproduces a weak input by construction. The two partial interventions supply the comparison.

The [touch comparison](../log/2026-12-13/0124-pascal-director-finds-targeted-rescues-almost.md) ended the isolated sensor investigation. Keep those cases separate from BOLT tests.
