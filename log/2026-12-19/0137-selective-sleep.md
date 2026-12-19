# Learning which local outcomes to retain and replay

Simulation only. Start from [the two-day experiment](0127-compass-nights.md).
Growth suggested saved corrections, which cannot value an experience.
L197 suggests matching the age of both competitors. L50 warns that one
fixed rule might suffice. Compare at the exact same sensory address
on its next completed movement. A missed address earns no feedback.
Expect reliable movements to favour updating and volatile ones to
sometimes favour the older trace. Unchanged outcomes under swapped
priorities would argue against a role for their addresses.

## Mechanism

Mendel extends the two Compass volumes in each animal. Each hemisphere
holds two plastic contacts per address, one for writing while awake and
one for reinstating pressure during sleep. Each contact compares four
directional components, derived from achieved motion along the private
bid. The wake comparison retains the incumbent and the original fixed
rate proposal. The sleep comparison retains both sides of the actual
night update. At the next completed visit, a local rule tracks normalized
reduction in squared error. The contacts drive a 5 by 5 by 7 Voice sheet.
Its neighbouring plane sets continuous write rates and replay amplitudes.
Priority is graded. An experience can be weakened without deleting it.
The designer supplied the index, error measure, learning rule and the
clock. The volume learns contact strengths. Outcomes never come from the
examiner. No external model, search or robot controller takes part.

## Matched trials

Run python -m pandora.cord_priority and compare the emitted JSON lines
with pandora/results/cord-priority.jsonl. Four days of 22 seconds with
seeds 71, 83 and 97 plus 100 per day. One genome. At dusk four, fork
learned, uniform, rotated and rest branches. Rotate apertures among
occupied addresses while retaining their multiset. Day five uses the
original seed plus 1000, with fresh sensor jitter and two interacting
simulated bodies. All branches retain daytime learning. These comparisons
use the usual eight-tick nights.

On the learned branch compare candidate forecasts against identical next
outcomes. Sum squared error across the four components and both sides.
For daytime updates use consecutive revisits within day five. For sleep
use the first revisit of an address occupied on day four. These are
dependent observations. The alternatives score a single update on the
recorded history. The separate moving branches test the resulting paths.

| Body | Wake pairs | Learned | Fixed | Keep | Sleep pairs | Learned | Uniform | Rotated | Rest |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Yin | 48 | .476854 | .494209 | .367480 | 30 | .238809 | .238812 | .238815 | .238152 |
| Yang | 60 | 14.621469 | 15.217524 | 22.524102 | 28 | 9.434383 | 9.428999 | 9.426923 | 9.558238 |

All six learned command digests differed from uniform, but visited
5 cm bin counts tied on all six. The daytime rule beat the fixed
update here, yet Yin did better still by keeping the prior forecast.
No reliable benefit from night priorities. Test held-out changes in
traction before trusting them. No claim of learned semantic importance.

## Long sleep

Run the following outside any existing simulator home, from the repo root.

    python -m pandora.cord_life --selective --home ../trial
    python -m pandora.cord_life --selective --home ../trial
    python -m pandora.cord_long ../trial/dusk-000002.json ../extended
    python -m pandora.cord_life --selective --home ../extended

Each sleep segment runs in a fresh Node worker. Six segments of 3000
ticks each represent 30 minutes at the assumed 10 Hz. An external clock
starts sleep. The genome supplies 40-tick spacing, .999985 slow retention
and .002 of the original plasticity per tick to avoid repeatedly applying
a full lesson. The original pressures re-excite four evolving fields per
hemisphere 450 times. The schedule, retention and learning rate change
together, so any difference cannot be attributed to duration alone.
Only one forecast is left for the next waking encounter. There is no
fictional reward during sleep. No light or motor commands leave the
sleeping volume. Checkpoints include pressure, wave state and fatigue.
A private continuation can use --from-dawn with an original lifetime
checkpoint in a new selective home. No private traces are published.

Run python -m unittest pandora.test_cord_priority pandora.test_cord_life
pandora.test_cord on one line. Nine checks passed, including a split
inside a burst, a new process and an uninterrupted control. Codex
assisted design, implementation and evaluation. The evaluator alone
counts explored area. No transfer to hardware tested.
