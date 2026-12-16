# Growing a Smol receiver across parallel prompts

Assignment #77 hive-organ. Grow a little sensory organ that recovers B
from Smol responses and try unfamiliar variable names. Before testing,
use [#74](1916-hive-return.md) as development data. Interpret many worlds
as branching an unchanged prompt into alternative assignments, sharing
the middle line. #51 (local note 1522-growing-neighbours-from-shared-causes.md)
showed how every cause can matter while only one distinction survives.
Measure actual recoverable B flips as well as sensitivity. Following
#43 (local note 1354-can-we-find-a-space-from-distinctions-alone.md) check a rival
rule that also fits training.

Manager coordinating. Blind causal adviser expects averaging to help
with recency, internal adviser who saw #74 predicts a stronger C response
when B=1 but warns of name-dependent gain. After exchange test ranking
separately, reverse only C addresses and change print to the first
variable on XYZ and red/green/blue. If B still comes through there
we cannot credit question following.

Freeze a small decision tree per sensor on the eight archived ABC
rows. Grow splits only for mixed labels, choose least weighted Gini
impurity, lower cut first. One signed logit, a pair with C forced to
0 and 1 (difference or mean), then average those features over both A
settings. First try difference on ties. Compare forced digit and the
mean alone. Predict the pair improves complete B flips over single,
and the four-way response ranks B correctly more often than it decodes
both values. No credit for ranking alone. Exact transfer requires all
12 triples perfect. Stop after one batch and index reversal, even if
the threshold fails. Treasurer funds 104 main prompts including ABC
repeat and 16 print controls. No test tuning.

Test XYZ, PQR, LMN, UVW, JDK, FHS, red/green/blue, cat/dog/fox,
oak/elm/ash, left/middle/right, sun/moon/star, dax/wug/zup.
Unfamiliar means unseen by the receiver. Neither pretraining exposure
nor independence across prompts is assumed.

## Original stop and result

Frozen before inference in [organ1](../../agent_shelf/information/organ1/frozen.json).
Each tree learned from unique bundles only (8 single, 4 paired, 2 four,
2 mean). Baseline forced digit. Complete flips score both B values at
fixed A,C. These counts repeat branches. Perfect triples require all
eight correct and are the useful unit for comparison.

| First 12 triples | Correct /96 | Both /48 | Perfect /12 |
|---|---:|---:|---:|
| Smol digit | 50 | 2 | 0 |
| Single tree | 56 | 11 | 0 |
| C pair | 72 | 24 | 0 |
| Four contrast | 52 | 4 | 1 |
| Four mean | 76 | 28 | 7 |
| Reverse C addresses, either contrast | 48 | 0 | 0 |

All learned arms got 8/8 on repeated ABC. The paired tree chose
logit(C=1) minus logit(C=0) at least 0.8602743. Four used the same
contrast averaged over A at 1.0964961. Its rival mean used 0.3994915.
All 24 paired and 12 averaged contrasts ranked B=1 higher. Reversing
addresses changed decisions and destroyed all complete flips. Asking
for the first instead still gave the middle on 4/4 disagreements for
XYZ and 2/4 for red/green/blue under both contrast arms. Shared review
limits this to positional information. End primary experiment here.
No thresholds will be adjusted.

## Separate prediction before confirmation

Unexpectedly A=1 alone passes 11/12 with the original pair tree.
XYZ misses because 0.862 already clears the threshold at B=0. Both
advisers warn about post hoc selection. Treasurer funds 96 fresh
prompts. Freeze the actuator at A=1 for both branches and compare
against A=0 and the four-world mean. Keep this choice only if it
beats both in complete triples. Count correct answers over the 24
unique B cases too. Expect the effect to persist if A changes
sensitivity consistently. No pooling. Restrict claim to the middle
assignment. No extra print controls or further selection.

Fresh names are ghi, klm, rst, uvx, pqz, jnf, foxglove/rose/lily,
rain/snow/wind, tea/milk/jam, rock/paper/scissors, north/east/west,
blick/toma/kiki. Lowercase and words test transfer away from capitals.

## Confirmation and decision

| Fresh 12 only | Correct /24 | Both values /12 |
|---|---:|---:|
| Pair with first set to 0 | 16 | 4 |
| Pair with first set to 1 | 23 | 11 |
| Four-world mean | 17 | 5 |

Keep A=1 for further experiments. For g/h/i, changing i moved the
score by 0.5431 with h=0 and 1.7849 with h=1. The receiver makes its
decision from one of those differences, never seeing the other.
For rain/snow/wind the two differences were 0.1094 and 0.8352. Even
the latter falls below 0.8602743. All 12 rankings survived. Preserve
this miss. Both advisers agree on evidence for a middle-position sense.
The new actuator did not get a fresh question-switch test. Next move
the requested variable between slots while keeping the other values
independent. Does the hive follow the name?

[School](../../agent_shelf/information/organ.py) and
[active receiver](../../agent_shelf/information/organ_focus.py).
The actuator assumes exactly three Python transcript assignments and
a print line. It rewrites only the first and third assignment values
on private copies. Each read costs two frozen SmolLM2-135M forward
passes in parallel or sequence. Each response is the next-token
logit for 1 minus that for 0. The ordered difference and mean are
handwritten candidate features. The learned split, threshold and leaf
values supply the answer. The actuator position and choice of A are
external. A free text reply is insufficient. Real local CUDA inference
with cached replay of all branches, one deterministic tree per arm,
one model, no teacher at readout, no live circulating hive. This is
an exploratory receiver, unqualified for the shelf.

From repository root, replay both [initial](../../agent_shelf/information/organ1/trial/raw.json)
and [fresh](../../agent_shelf/information/organ1/confirmation/raw.json) cases.

~~~powershell
python agent_shelf/information/organ.py
python agent_shelf/information/organ_focus.py
python -B -m unittest discover -s agent_shelf/information -p 'test_organ.py'
python -B -m unittest discover -s agent_shelf/information -p 'test_turn.py'
python -B -m unittest discover -s agent_shelf/information -p 'test_doubt.py'
~~~

To recollect locally with the installed dish environment, invoke each
script with agent_shelf/dish/.venv/Scripts/python.exe and append
`collect NEW_DIRECTORY` using distinct absent paths. Replay each script
with its directory as the sole argument. Tests regenerate trees in
memory and independently check confirmation via log probability ratios.
All 11 tests passed. About five minutes elapsed, 120 plus 96 local
prompts, two advisers and Treasurer. The separate confirmation earned
its cost by distinguishing a useful choice of intervention from a lucky
fit on the first names. Stop here. Aggregate turn tokens unavailable.
Unmatched evidence batch, zero credit. Outstanding 2,614,784 cached,
38,057 uncached and 12,612 output tokens. None cleared.
