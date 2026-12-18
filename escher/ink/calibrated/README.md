# How much paper belongs to a point?

Open docs/argiope/play.escher-wings.html#territory. At the proposed
fork on Reed seed 47 the 215 pixels in amber belong to the red point.
Click near the narrow diagonal gap around (130,88) in wing coordinates.
Its 17 pixels provoke a different choice at the same print pressure.
The second point is a browser probe. The chosen seed exercised all
three routes. The two other seeds chose one route each while active.

## Rerun from the repository root

Use the same environment as ../README.md. The first two commands
reproduce the failed pilots. The third is the calibrated school.

```
python -m pandora.wing_territory
python -m pandora.wing_pressure raw
python -m pandora.wing_pressure
python -m pandora ship build
python -m pandora.check_territory
python -m pandora.check_ink_duet
```

All use the Comet and Reed pixel specimens and the earlier fixed
pressure press. Compare ../rest/scores.json for the old flat baseline.
Each trial starts with the same 24 full-budget turns. Reed then drops
to 6,984 ink pixels for the remaining 24 decisions.

## What was taught

On each turn of a local-only Comet trajectory, compare the same
impression with the hand's preferred fork and with a fork selected
after eight whole-wing proofs. In school only, score all three at
third size with the existing independent paper component count.
Each seed has 24 teaching examples. No Reed outcomes enter training.
Reed is a development specimen because the pilots informed design.
Its transpose tests an orientation change on the same shape.

The area-only pilot tried learning two rewards with one sensory
address. Two seeds rested throughout. Even a rest could change the
first impression in this pilot because the press reapplied a correction.
The next two versions bypass the press entirely on a rest. The raw
two-address pilot on Reed 11 requested every turn, losing 297 pins.
Its Comet pressure range was only 3725 to 3783 on a 4095 scale.
Calibration centres and scales each signal by its Comet training mean
and population standard deviation. Those values are external sensor
calibration, saved alongside the live weights.

A new validated Mendel artist profile slows the contact gain to 0.025.
Original 0.75 profiles remain supported. Two contact addresses in
the Voice lattice receive isolated impulses. Local updates use the
same artist learning rule, 60 shuffled passes, seeded per board.
The first address receives the pressure cutoff of the previous print
and a unit reference. Its positive target means either action beat
rest. The second sees territory and a unit reference. On improving
examples it gets a positive target only if review beat local. This
second lesson balances the two classes by repeating the smaller one.
A nonpositive first motor response means rest. Otherwise a positive
second response requests review. The hand draws locally by default.
The alternate pupil gets the shortest proposed ray in place of area.

The area sensor inserts one hypothetical site at the proposed centre.
Within a radius of 16, it counts pixels strictly closer to that centre
than to any current ink pixel. Its search radius of 32 is sufficient by
the triangle inequality. The browser test checks two probes against
an independent all-site distance calculation. This is a clipped
Voronoi cell of a point. It does not measure a whole branch, identify
individual veins or estimate distant territory changes.

The studio supplies both artists' fork proposals, ink mechanics,
question and answer ports, sensing, training rewards, and the flat
eight-proof reviewer. Frozen contacts control only the three-way
route. No online plasticity or learned review mechanism is claimed.
Each calibrated test restarts the isolated worker and reproduces the
full pupil trace exactly. The motor and mesh cuts must stay silent and
preserve the cut image. The browser reuses the tissue on saved prints.

## Results

| Reed | Third-size cells for 11, 29, 47 | Mean across origins |
|---|---|---:|
| Pressure and territory | 74, 68, 70 | 70.19 |
| Same rests, local hand | 74, 68, 70 | 71.22 |
| Same routes, shifted proof addresses | 74, 66, 70 | 70.89 |
| Same rests, review all active turns | 74, 68, 73 | 69.81 |
| Pressure and ray length | 74, 68, 73 | 70.26 |
| Frozen newborn | 72, 47, 72 | 64.70 |
| Motor or mesh cut | 63, 59, 60 | 63.74 |
| Earlier flat guide | 73, 69, 73 | 70.89 |

The learned area pupil asked 0, 8 and 1 times. Each rested 16 times.
A whole-wing request caused six missing centreline pixels on Reed 29.
The local-only schedule had zero missing. Transposed scores were
73, 70, 73 against 73, 69, 73 at matched local timing. One point
of separation is inconclusive. The signal can affect a decision.
Improvement through routing remains unproven.
