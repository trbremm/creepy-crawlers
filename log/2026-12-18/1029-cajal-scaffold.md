# Can learned touch teach a new sense, then step aside?

Owner goal: Research that, all hands on-board. Test whether a brain
can borrow competence, learn independently, release help and recruit
it again. Pandora #298 at 5f4d5663dd1c372ec9b346feebe6d9a2cbc80613.
Prediction before running. Intervenability. Pandora growth had no
matching local case. Lookup L32 and L153 suggest naming the scaffold
and comparing after disconnection. Oppenheimer's broad search led to
the [shelf write failure](../2026-12-12/0040-routed-shelf-writes-arrive-but-miss-the.md).
Check the receiver. Reuse the [cart](../2026-12-17/2140-executive-repair.md)
and its direct MotorBranch. Earlier sham returns killed all-four
repair. Here the actual supplier is reliable tactile sensation and
whatever the field learns to do with it before seeing any lamps.
No heading rule, teacher motor, new interpreter or hive in the loop.

Predict that withdrawing automatic touch halfway through will beat
permanent help on a frozen disconnected exam. To credit beneficial
transfer it must also beat never having help during lamp learning.
Predict that voluntary help will return after reversal more often
than in a stable twin, then decline as unassisted choices recover.
Compare a twin denied help from the identical pre-reversal state.
Count every assigned pair, including failed founders, and distinguish
the first motor from completed movement. A fall in requests alone
cannot pass. Use initial seeds 237–244, then locked repeat 245–260,
each with both opposite lamp assignments. All anatomy reused.

## Follow-up prediction

On 237 the first action could be correct yet a disconnected feeler
was requested repeatedly after pressing. Lookup L09 suggests isolating
the missing operation. Predict that restoring only post-press feedback
will rescue more completed tasks than restoring only pre-press feedback.
Also test voluntary requests with aid available on a random eight
episodes per sixteen during training, rates and costs unchanged.
Predict more independent completions than continuous access. Retain
the original runs and require an exact replay. All boards reused.

## One more distinction

The request condition gave one independently successful twin out
of 48, making a re-recruitment test almost empty. Fade gave 28.
Return to those checkpoints. Before running, predict that among
these 28, reversing with optional touch will yield more first-move
requests followed by relearned unaided success than stable controls.
Require both disconnected starts with correct first press and movement,
some request in a frozen intermediate exam, and no request at end.
Compare reverse with touch denied. Also give the same external fade
to naive fields to distinguish previous tactile learning from mere
availability. No selection by future outcome. Reused worlds.

## Final decision before the intermittent reoffer

After the continuous reoffer no reverse twin regained full autonomy.
Because even denied twins sometimes requested help then passed,
require actual usefulness. At checkpoints 16 through 112, an intact
trial must voluntarily start with touch and move while the frozen
touch-cut copy fails from the same world. Then demand both first
choices right and both unaided starts completed without requests at
128. Interleave availability on half the practice episodes in each
block, with no schedule supplied to the volume. Predict some useful
returns followed by release, more after reversal than with stable
lamps. Same 28 learned states, exploratory only.

## Method and Council challenges

The stock grow CLI lacks this cart. Pandora runs the existing closed-loop
[repair body](../../pandora/executive_repair.py), validated Mendel
branch-motor-v1 and unmodified [volume](../../volumes/motor_branch.py).
Four actions: 0 or 1 toggles A or B and extinguishes light, 2 requests
both latch heights until next press, 3 tries to move. A request costs
.07 even when disconnected, press .09, movement +1 if clear or -1 if
blocked. Timeout at eight pays -1. No motor coaching or hive. The
environment supplies the light, touch, budget, outcome and schedules.
Contact populations carry the learned action weights. No new anatomical
growth or representation of uncertainty. No hidden clock or internal
memory of having asked between steps. A failed request that leaves
sensation unchanged repeats forever with exploration off.

[School](../../pandora/scaffold_cart.py). Begin with 400 practice
episodes with no light, optional touch and balanced latch masks 0–3.
Frozen tests covered 83/96 masks by forward movement. Include every
founder. Clone each into two worlds with opposite lamp conventions.
Train 256 episodes on one raised latch with eight starts per side per
16-trial block. All arms share worlds and starting random state.
Exploration trajectories diverge with action count. Each final exam
crosses two starts with each of 48 trained copies at zero exploration
without further learning. These 96 starts are exhaustive familiar inputs,
not 96 independent training runs. First counts only an immediate correct
press. Independent completion requires moving with no tactile information.
Full requires both starts moved and both initial presses correct.

Automatic support supplies current heights before each move for free.
Fade means one abrupt cut after 128 episodes. Sham supplies a random
one-raised pattern fixed for each of the first 128 episodes instead,
so it lacks both accuracy and contact dynamics. Request alone means
only the creature's own action accesses heights. None disables touch
throughout lamp learning. Naive omits all pretraining. Intermittent
allows requested touch in eight random episodes per block. For early
versus late cuts allow requests only before or only after a press.

Chomsky, Mendel and Turing called for opposite mappings from cloned
tissue. Gauss wanted every opportunity counted. Thiago warned fewer
requests can reflect cost alone. We held cost constant and measured
independent performance. Mozart, BrownianMotion and Darwin asked for
stable twins, timing and denial. Einstein proposed matching exact
request counts at shuffled times. This remains open. Random availability
does not match actual exposures. Oppenheimer supplied local retrieval.

## Results

| Lamp training | First after cut | Moved after cut | Full /48 | Both conventions full /24 |
|---|---:|---:|---:|---:|
| None after touch practice | 48 | 39 | 5 | 0 |
| Permanent automatic | 5 | 0 | 0 | 0 |
| Automatic then cut | 74 | 69 | 28 | 8 |
| Random then cut | 54 | 49 | 12 | 0 |
| Voluntary | 47 | 2 | 1 | 0 |
| Voluntary intermittent | 54 | 43 | 9 | 1 |
| Naive, no aid | 50 | 43 | 10 | 2 |

Automatic then cut beat none in 18 anatomies, tied five and lost one.
Movement was 24 versus 14 of 32 first, 45 versus 25 of 64 repeat.
**Counterexample to the stronger teaching claim:** naive plus the same
automatic fade moved 83/96 with 39/48 full. The scaffold's information
and practice schedule suffice here without prior mastery of touch.
Earlier tactile practice also adds 400 learning episodes. The comparison
cannot isolate their effects from the skill itself.

Permanent supplied 96/96 connected. Voluntary supplied 90/96. Restoring
only pre-press touch yielded 2/96 versus 46/96 after a press.
On 237 reversed wiring, the voluntary paths without feedback were
02222222 and 12222222. Post-press restoration yielded 023 and 123.
Both fade twins instead produced 03 for A and 13 for B despite opposite
lamps. The paths list actual raised side first, not light address.

After voluntary learning only one twin was full. After 128 more episodes,
reverse with touch yielded 1/96 disconnected moves, stable 4 and reversed
denied 45. Reoffer instead from the 28 full fade twins. All 28 asked
in at least one frozen exam on reversal, 27 stable. At 16 episodes
first-action requests were 41/56 versus 13/56. Final independent
movement was 1/56 reversed, 2/56 stable, 25/56 reversed denied.
Zero reversed regained full independence. Four denied twins asked
then stopped and passed, though help was impossible. This is why
a request alone cannot establish that help contributed.

## Useful help and release

With intermittent reoffer, 26/28 reversed twins showed a paired rescue
before episode 128. Zero passed the final strict independent test.
With stable light 13/28 showed a rescue, 13/28 finished independently
and five did both. This falsifies the predicted advantage after reversal.
The frozen probes test capacity at intervals, not a reconstruction of
every training decision. A rescue proves online usefulness, not that
the request caused later learning.

Try seed 237, convention 0, unchanged. At episode 16 the paths were
00000000 and 10000000. At 32 the cart asked first and moved on 2023
and 2123. Disconnect the feelers there and both trials stick on
22222222. At 48 it used 03 and 13 even with touch available. This
is consistent with external intermittency shaping use. It does not
demonstrate self-generated scaffolding. Next separate access to evidence
from the ability to remember a failed request. The current volume sees
the same input after a failed touch as before. No amount of training
can make its frozen deterministic readout choose differently on those
identical inputs. Compare a local contact trace across withdrawal with
a time-matched blank trace before changing the reward.

## Replay

The stock cart has no grow route. We added an offline Pandora school
and controlled availability in the body. Codex supplied this harness
and the Council advised on controls. No model supplies choices. Cajal
ran the simulations. Three file batches for the final test.

    python -B -m pandora.scaffold_cart 237 261
    python -B -m pandora.scaffold_cuts 237 261
    python -B -m pandora.scaffold_return 237 261
    python -B -m pandora.scaffold_borrow 237 245
    python -B -m pandora.scaffold_borrow 245 253
    python -B -m pandora.scaffold_borrow 253 261
    python -B -m pandora.scaffold_audit
    python -B -m unittest pandora.test_scaffold_cart pandora.test_executive_repair
    python -m pandora growth check

See [summary](../../pandora/results/scaffold/summary.json),
[237 reoffer](../../pandora/results/scaffold/borrow-237.json) and
[verification lead](../../debt/pool/2026-12-18-temporary-tactile-access-helps-later-unassisted.md). Trace columns are training
moves completed per block, unaided first choices, unaided moves,
and first requests on two connected frozen starts. Borrow checks
contain connected string, disconnected string and rescue flag.
The blocked socket and file test replays seed 237 training, restart
and reversal in a fresh process. Eight school and predecessor tests
passed. Growth check passed 22 tests and nine practice replays.
