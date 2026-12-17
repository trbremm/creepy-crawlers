# Does an animal check after its own consequential mistake?

Have the Council run the experiment. Let's see if we can grow the ability to question an accepted relationship and recover from a mistake without explicitly programming it.

Prediction before running at af08b34b24edd304d7ceba6ae04706e5aa67f976.
Pandora lab #238. The generic grow CLI lacks this body. Reuse
[the Council fork](2133-executive-council.md) and [association](1632-association.md).
Lookup consequence found habituation to repeated encounters, which
has no competing motor port. Use Mendel's validated four-afferent
branch growth and mature contacts. Add the missing generic four-motor
plastic readout, with local contact weights, shared delayed reward
and exploration. The body supplies movements, costs, physical changes
and persistent touch until a press. It never picks an action.

Predict that imperfect lamps will elicit some completed wrong presses.
From identical states immediately after such a press, intact touch
should support more exact repair and resumption than cut or exchanged
touch. A blind sequence can solve one of four equally likely forks.
If only the both-raised condition succeeds, or if sensory cuts leave
the paired decisions unchanged, doubt consequence-based checking.
Test true continuation separately from imposed forks. No credit for
a correct act that never followed a wrong press. Score prevention
separately. Freeze learning and exploration at exam. Use seeds 237–244
for development, reserve 245–260 for a locked repeat. Report all starts,
including ones with no error. No claim to conscious doubt.

## First result and follow-up prediction

On 237–244 at 800 lifetimes of up to eight moves (one lifetime here
means one short episode with learned state carried across episodes),
the one-hop variant scored 15/32 exact forks, 4/14 repairs after
an actual wrong first press. Boards 238 and 244 looped. Locked repeat
245–260 got 34/64 and 9/27. The matched original contact control did
better overall (59/96, 21/41). Keep all runs. No new growth rule needed
for the next check. Return to the direct layout for a developmental
comparison. This selection uses known boards. Lookup L200 and Librarian
suggest preserving the question that separates candidate actions.

Before testing: teach a lamp with perfect reliability for 800 episodes.
Require both lamps to cause an immediate corresponding press even
when secretly wrong. Fork that learned state. Continue with 800 more
episodes of reliable light or a light independent of the latches,
using the same initial conditions and random seeds. Predict more
new inspections before the first press under changed reliability.
Demand both contradictory starts yield touch, press the actually
raised latch and advance, with no wrong presses. Exchanging tactile
channels should defeat that choice. Unchanged checking in the reliable
copy challenges a learning interpretation. A new constant side choice
does not qualify. Check post-error forks independently.

The perfect-to-chance fork failed the strict test (0/7 previously
lamp-led agents passed after change, 1/7 stable). Lookup L212 suggests
crossing current signal with history. Test the already recorded 7/8
training histories from direct instead, using the same two continuations
but stable stays 7/8. No rate, reward or environment changes. Expect
a board with experience of real repairs to switch to prevention more
readily. Report all six lamp-led boards, including any that already
fail to advance under a correct lamp. This second cohort overlaps the
first and is exploratory. A mismatch to original first-phase actions
invalidates the comparison.

## Suppliers and controls

This is a closed-loop simulated cart. The [grammar](../../mendel/motor_branch.py)
reuses branch-association-v1 development from 512 fixed walks per board.
The [volume](../../volumes/motor_branch.py) uses the existing 3D mature
sites. Each active local input pattern has four plastic efferents.
One-hop sites also see channels meeting at adjacent mature sites.
Direct uses only each site's own channels. Each tick evaluates the
actual contact population, averages its four drives and expresses the
largest (tie to lowest index). The volume explores uniformly on 16%
of training actions. For the selected efferent each active site adds
0.18 times the discrepancy between observed return (pulse plus 0.96
times maximum next drive unless terminal) and the emitted drive.
No correct side, motor sequence, confidence threshold, recovery rule
or success label per press. The plasticity rule, competition, supplied
growth traces and four actions are designed. This is a new experimental
motor interpreter, not evidence that the anatomy itself evolved or
that 3D embedding is necessary. A tabular learner may suffice too.

The [fixture](../../pandora/executive_repair.py) supplies one raised latch
and a lamp (normally 7/8 reliable). Codes 0 and 1 press A or B, flipping
the corresponding bit, consuming the lamp and lifting the feelers.
Code 2 feels both heights until a press. Code 3 attempts to roll forward
and ends the episode. Forward pays +1 if clear or -1 if blocked, a
press costs .09, feeling .07. Timeout at eight moves replaces the last
cost with -1. Sham replaces terminal return by independent fair signs,
preserving other costs but not reward frequency. In frozen tests no
training signals, exploration or timer enter the field. Lamp and touch
are separate sensory pairs. The field has no recurrent state between
choices beyond learned weights. The body retains contact. No model or
controller supplies a move. No hardware run.

Counterfactual masks 0,1,2,3 mean neither, A, B or both raised. A wrong
first press raises the flush latch and leaves both up. The full body
and brain then have blank sensors and identical frozen state across
starts on that board. Fork there with up to six subsequent actions,
allowing inspections but requiring exactly one press per raised latch,
no extra presses and a successful advance. The untouched branch with
both raised is the actual world. Every natural continuation is checked
against the corresponding suffix with its remaining budget. The main
fork assay runs even for boards that never made that error. Count them
separately. No reset or assisted clearance earns natural recovery.

## Council controls

Independent in-memory checks, reproduced in [audit](../../pandora/repair_audit.py).
Einstein found 3392 blind strings of length zero through six that clear
one of four states exactly, 2069 that solve none. Mozart enumerated all
256 schedules from four delays to repair sets. One wins 16/16 with the
answer leaked through delay. All win 4/16 with balanced delays. This
fixture exposes no clock. Chomsky's one-inspection oracle wins 4/4
and drops to 2/4 on swapped or duplicate touch. Both symmetric cases
survive. The oracle can remember a two-press plan. Our field gets
no such plan. Mendel counted 2688 mature sites. Just 8/24 boards have
a direct joint touch site, 8/24 a joint light site, 2/24 all four
at once. Cajal compared natural versus externally imposed errors and
checked whether the response survived contact and motor cuts.

## Results

| Board condition | Exact forks /96 | All four /24 | Unassisted repairs / wrong first presses | Cart advances /96 starts |
|---|---:|---:|---:|---:|
| One-hop | 49 | 5 | 13/41 | 60 |
| Direct | 59 | 10 | 21/41 | 71 |
| One-hop random terminal | 20 | 0 | 0/28 | 21 |
| Direct random terminal | 13 | 0 | 0/30 | 14 |

Each board has four starts crossing raised side and lamp, so half
the exam lamps mislead. One history per anatomy. Arms can cause
different errors. The last two columns include both indicated and
misleading starts. Do not compare conditional repair as if the same
cases failed. Never-trained fields got zero forks. On the direct
boards the intact scores by mask were 22,14,11,12. Touch cut gave
3,0,0,0. Exchanging feelers gave 22,3,2,2 and copying A to B gave
22,8,0,0. Disconnecting motors yielded zero. There were 197 requested
inspections over 96 intact direct forks, including loops. The oracle
uses 96. Direct boards with a joint touch site passed all four on 5/8,
the rest on 5/16. No causal claim for that grouping.

On direct, 22 boards actually made a wrong first press in the exam.
Nine of those also passed all four forks. Six always pressed the lit
side immediately under both lamp values and both hidden states. Of
these six, 241 and 259 also passed every fork. Board 241 pressed B
while A was raised. It then felt both, pressed A, felt B, pressed B,
felt clear and moved. Intervening to clear both after the wrong
press instead produced touch then advance. Here a successful outcome
cannot be a merely pending press. But the first check is habitual:
the field sees the same blank observation after every press. It can
recover reactively without representing its own error.

### Revision of an accepted association

[Paired continuations](../../pandora/repair_adaptation.py) replay the
same pre-change checkpoint with the same initial world sequence, cost,
exploration settings and seed. Choices change episode length, so random
draws within episodes need not stay aligned. After perfect lamps,
0/7 passed both misleading starts by inspecting first after degradation,
versus 1/7 stable. After initially occasional bad lamps, 1/6 passed in
each arm. These counts require checking on both lamp values and exact
completion on both misleading starts. The seven and six groups overlap.

On 259 the earlier field followed either lamp, recovered after both
wrong uses, then after degradation inspected first on every start and
completed all four without a wrong press. Swapping feelers broke both
misleading starts. Its stable sibling repeatedly pressed B. Board 254
passed the stable inspection test instead. This is a witness to an
acquired change, weak evidence for why it changed. Always checking is
enough here. No reliable selective skepticism, internal comparison of
belief with observation, transfer to other operations or replacement
for a whole creature is established. Next present reliable and weak
cues within one life, charge for inspection and compare against always
checking across unseen layouts. Test a delay after withdrawing contact.

## Reproduce

Run from the root with Python 3.11+ in order. The assessment programs
write only under pandora/results/repair. The [counts and physical
trace](../../pandora/results/repair/audit.json) and [frozen 241](../../pandora/results/repair/brain-241.json)
are included. In starts, strings are motor codes in order, and in
fork arrays the position is the mask. No timer channel or object IDs.

    python -B -m pandora.executive_repair
    python -B -m pandora.executive_repair --start 245 --stop 261 --name repeat
    python -B -m pandora.executive_repair --stop 261 --name sham --sham
    python -B -m pandora.executive_repair --stop 261 --spread 0 --name direct
    python -B -m pandora.executive_repair --stop 261 --spread 0 --sham --name sham_direct
    python -B -m pandora.repair_adaptation
    python -B -m pandora.repair_adaptation --occasional
    python -B -m pandora.repair_audit
    python -B -m unittest pandora.test_executive_repair pandora.test_association_school pandora.test_priority_school
    python -B -m pandora.try_repair
    python -B -m pandora.try_repair --fork 0
    python -B -m pandora.try_repair --fork 1 --arm swap

Twelve tests passed. Isolated interpreters with an audited file
allowlist and denied sockets and subprocesses reproduced 241 and 259
including learning after restart. An initial test harness blocked its
own imports. Preload standard libraries and execute the six allowed
modules from source. No outside calls attempted on final runs.
[Verification lead](../../debt/pool/2026-12-17-learned-tactile-choices-can-repair-a-wrong.md). No deployment.
