# What does the body teach two copies of one genome?

Two simulated balls meet the same acceleration and spin at the entrance
to a narrow passage. The slot opens on opposite sides in their two worlds.
Both initially try forward. At one shared cue both try left next. In one
world that works. In the other the ball stays put and tries right on the
third visit. Transplant the acquired contacts and the choices reverse.

This is a proof of concept for an acquired preference. The world supplies
a regularity. We supplied the senses, available actions, optimistic initial
contacts and an appetite for net travel. The learner acquired which of
those actions pays off at each sensory address. It has no wall label,
turn instruction from the examiner or model of the slot.

## Design and prediction

From a3af71db2. L233 and the paired [turn test](2139-chorus-turn.md)
suggest separate four-slice inlets, with cuts at adjacent delays. L208
suggests interrupting the route and checking actual body travel. The
[terrain tree](../2026-12-12/1548-bolt-curved.md) requires fresh routing
state on each query. The [plastic hinge](../2026-12-16/0000-plastic-tree.md)
can lose addresses. Keep the route frozen and change contacts at its
leaves. The Babel word prompt has no motor supplier. Retain the
[gland](2119-chronos-gland.md) and its simpler comparisons.

I predicted that exchanging only the acquired contacts would carry the
preference into the opposite world. I also expected timing to matter
when an opposing pulse erased a recent integral. These are development
comparisons. The second time scale was added after the single trace
failed on adjacent delays. No sealed test was used.

## Anatomy

1. Mendel validates the bolt-chorus card. Six axes have independent
   pairs of opposing 128-site Chorus fields, 1,536 recurrent values.
   They share one four-slice geometry and projection weights. Ridge
   practice on 3,072 synthetic samples teaches the present and four
   ticks ago. No motor targets enter that fit. No live sample tape.
2. Gravity subtraction uses pitch and roll. The inlet represents up to
   one g of residual per axis and 360 degrees/s, saturating outside.
   Fast signed area leaks over 0.85 s. A second 0.32 s filter tracks
   that area. Physical elapsed time drives both. A gap over 0.4 s
   clears them. The delayed Chorus port counts samples instead.
3. The reconstructed planar acceleration enters the Aster gland
   integrator. The z rate transports old planar momentum through the
   estimated turn. Angular x and y contribute to memory only. This is
   an upright planar approximation. Gyro scale, sign and timestamp
   alignment remain uncalibrated on both physical devices.
4. On an eligible query the 16 upward contacts group positive and
   negative translation and rotation. Each group has three integrated
   contacts plus a delayed x acceleration or z rate contact. Four
   regional bits select one of 16 addresses via the frozen listening
   tree. Its seven microsteps occur inside a query. This compression
   loses axis identity within a group. Missing rates abstain from
   addressed reads and writes. The old reader can still act.
5. The address supplies learned disagreement to the original Voice
   ask/reuse/wait competition. On ask, three initially equal contacts
   excite a second Voice field for forward and the two quarter turns.
   The volume chooses by displacement. It remembers the active address,
   contact and starting locator until the response. The active gain
   moves 60% toward measured net travel divided by 10 cm, saturated at
   one. The taught value of travel, initial tie order, sensitive axes,
   silence criterion and action repertoire are supplied. A shove can
   earn false credit. No map, source identification or independent
   collision sensor is demonstrated.

## Comparisons

For each of three practice orders, both worlds get identical synthetic
cue sequences. The sign product of two independently presented channels
and the world's convention determine which outlet admits travel. This
relationship exists only in the evaluator. Actual speed and position
follow the chosen command through a first-order plant. Passing means
over 10 cm of simulated travel down the open slot. All other directions
are blocked. A constant side would pass 24/48. Muted contacts default
to forward, explaining the lower zero score.

| Probe | Passes |
| --- | ---: |
| Practice rounds 1, 2, 3, 4 | 0, 12, 24, 24 of 24 |
| Unfamiliar cue strengths | 48/48 |
| Remove either sensory family, mute routing or read no weights | 0/48 each |
| Swap angular polarity addresses or transplant opposite memories | 0/48 each |
| Flat lookup, direct integration or gland off | 48/48 each |

The first-move test deliberately resets transient state between bouts
and keeps the 16 contacts. Separate uninterrupted runs on order 71
changed the slot every 79 ticks. Over both worlds the dual trace picked
the open direction 40/43 times, direct integration 41/43 and fresh
learning 37/49. The continuous test adds the body's acceleration to
the input. The supplied signals are stylized. This is weak evidence
for a practical advantage.

## What timing changed

Each first pulse is followed two samples later by its opposite, scaled
to cancel the simple leaky integral. We varied the first pulse's lead
before the first choice. Counts below are out of 48.

| Reader | 3 samples | 4 samples | 5 samples |
| --- | ---: | ---: | ---: |
| Original Chorus plus one integral | 0 | 48 | 0 |
| Matched fixed delay plus one integral | 0 | 48 | 0 |
| Chorus plus two time scales | 24 | 48 | 24 |
| Direct input plus two time scales | 24 | 24 | 0 |

A fixed delay tied the original. The slower contact rescued half the
shifted cases. The ability to carry a sign, retrieve a particular
address and turn that memory into useful behavior are distinct.
The curved tree is a working route. Flat lookup matched it. Neither the
tree nor the gland has earned a superiority claim. Test irregular
intervals and novel axis combinations before expanding the address bank.

## Reproduce

From the repository root with Python, NumPy and Node, include docs/volume
and docs/bolt/recall in sparse checkouts. Run the tests in the BOLT
environment. The study is offline and has no BLE dependency.

    python -B -m pandora.chronos_confluence
    python -B -m unittest pandora.test_chronos_confluence pandora.test_chronos_pair pandora.test_value sphero.check_hardware

Compare the [first run](../../pandora/results/chronos-confluence.json)
with the [dual trace](../../pandora/results/chronos-confluence-dual.json).
The latter includes single trace controls. The restart test sends a
mid-roll checkpoint to a fresh Node process and compares subsequent
commands and final tissue exactly. The live server starts fresh on
each Start. GPT assisted the design. Neither the hive nor a remote
model participates in live control. This is a [lead](../../debt/pool/2026-12-18-chronos-curved-motion-contacts-transfer.md)
with one ear geometry and three practice orders.

## Physical smoke check

Both devices returned complete accelerometer and changing three-axis gyro
readings while running concurrently. Both revisited memory contacts.
This checks transport and activity only. There was no independent tracking
or calibration reference.
