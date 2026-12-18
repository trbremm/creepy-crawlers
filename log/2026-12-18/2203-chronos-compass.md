# Does the motor field have a way back?

The [slot fixture](2147-chronos-confluence.md) rewarded a choice between
two exits. Its three absolute headings omitted the opposite of the first
roll. Turning left or right repeatedly could never request that direction.
Both local recordings showed positive mean forward displacement under
heading zero and opposite lateral signs under 90 and 270 degrees. There
is no compass calibration linking that axis to geographic south.

## Prediction and reuse

The robot shelf suggested paired signed outputs. The [lamp experiment](../2026-12-12/1817-can-bolt-see-a-lamp-through-movement.md)
suggested checking bearings in a separate world with no access from the
brain to true pose. Keep the four-slice Chorus ears, curved address, gland,
Voice tissue and inquiry loop. We expect every SDK degree to be reachable
and translation to cross both signs of each axis. A spinning ball with
one-way travel would fail the second check even with varied commands.

## Mechanism

The validated bolt-compass genome supplies two opposing pairs on the
elastic lattice. Read displacement differences as x and y. Only the SDK
encoder rounds the angle. At each addressed leaf, reinforce the observed
displacement in proportion to travel along the attempted direction.
An exploratory vector rotates more after poor progress and combines with
the recalled vector at the next pulse. This turn law, the starting vector
and the incentive are designed. The contacts adapt during play. The two
animals start from the same genome and have independent state. Start
creates new tissue. There is no live language model.

## Model and boundaries

Fit the short-roll response to rounded median along-command displacements
on the first half of each previous recording. At 100 ms spacing the six
points for Yin were 0, 1, 26, 39, 33 and 24 mm. Yang gave 0, 0, 20, 50,
60 and 55 mm. The second halves ended at 30 and 50 mm. The maximum
pointwise discrepancy against the later medians was 10 mm. These are
frame-indexed summaries with irregular timestamps, no sealed test and no
external camera. The two runs had 58 and 120 complete roll onsets.
Selected turns ending over 55 degrees from the start had a median near
zero change at frame one and about 90 degrees at frame four. The later
Yang median already reached 69 degrees by frame two. Our nominal model
only reaches 22 degrees there. It misses fast turns.

The arena superposes delayed pulse responses in two dimensions. It
models recoil, yaw lag, bounded walls, noisy sensors and sampling jitter.
Only packets go back to the same worker used on the dashboard. Practice
samples arbitrary angles and motor levels. The earlier recordings cannot
validate oblique travel, linear speed scaling, long drives, wall bounce,
gyro polarity or roll and pitch. The model assumes an upright body and
approximates locator motion. It does not simulate two balls colliding.

## Reproduce

    python -B -m unittest pandora.test_compass pandora.test_chronos_confluence pandora.test_chronos_pair pandora.test_value sphero.check_hardware
    python -B -m pandora.chronos_confluence

The circle test injects 360 phases into neutral memory, steps the motor
tissue and uses the physical encoder. All 360 expected headings passed.
This tests reachability. A different test silences recall and changes
the decisions. A fresh process resumes mid-pulse exactly.
See the [closed-loop trials](../../pandora/results/compass.json) for the
directions actually used. Three timing and noise seeds per body share
one anatomy. No physical navigation improvement is established.
Use simultaneous overhead tracking and locator readings on oblique rolls
for the next check.

All six 900-frame runs requested all four quadrants with 9 to 10 distinct
SDK headings each. Counting velocity above 35 mm/s at least five degrees
inside a quadrant, five runs reached all four. Yang seed 83 reached three,
missing the fourth. All six translated along both signs of both axes.
Quadrants here describe directions of motion, not positions in the arena.
Coverage is no guarantee of zero drift or effective navigation.
