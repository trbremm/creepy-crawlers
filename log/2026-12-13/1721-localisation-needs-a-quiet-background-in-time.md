## 2026-12-13 17:21 — Localisation needs a quiet background, in time too; real parts share a difference only near rest


Results for [17:18](1718-prediction-does-localisation-need-the-quiet.md) (owner RESEARCH 17:11). One agent in all roles, sequential; about 40 minutes, under a minute of compute.

## Part 1: does localisation need the quiet background? Yes, and the background includes the previous moment

`python volumes/localisation.py` ([output](../../volumes/results/localisation.txt)): ring 32, 4,000 random worlds per row (one sampling seed; the gaps below are far larger than sampling noise), mean reach of a one-bit difference in cells (16 = whole ring).

| rule | previous row | t = 8 | t = 16 | t = 64 |
|---|---|---|---|---|
| AND | empty | 0.61 | 0.25 | 0.10 |
| AND | full | 4.62 | 8.94 | 15.31 |
| AND | random | 1.76 | 1.99 | 2.03 |
| NOR | empty | 4.58 | 8.84 | 15.29 |
| NOR | full | 0.64 | 0.22 | 0.09 |
| OR | any | 3.0-3.7 | 5.8-7.3 | 14.9-15.6 |

- **Prediction 1 held:** NOR from a full previous row is AND from an empty one (the complement identity), so "AND localises, NOR scrambles" was never about the rule alone.
- **Prediction 2 held:** AND from a full previous row scrambles like NOR.
- **Prediction 3 wrong:** a random previous row does not scramble AND; reach stays at about 2 cells for 64 steps. Noise in the past widens the footprint but keeps it bounded.
- **Prediction 4 half right:** with an empty previous row, AND stays local up to about 65% ones in the current row (0.54 cells at t = 64), is bounded but wider at 80% (2.6), and spreads at 95% (9.7). The crossover is near 80%, not 50%.
- OR scrambles from every background: linear spread plus a meeting needs no help from the background.

So localisation needs the rule's resting state in both the current and the previous row: a quiet present and a quiet past. The algebra (a single-term meeting) is necessary, not sufficient.

## Part 2: the same instrument on real shelf boards

`python volumes/worlds_instrument.py` ([output](../../volumes/results/worlds_instrument.txt); [range sweep](../../volumes/results/worlds_instrument_range.txt)): 120 random input contexts of 10 ticks per board, a nudge of 0.02 on one input at tick 2, twins compared. Calibration: sum CD 0, align 1; product CD 1.0, align 0.0.

| board (role) | CD | align | persist | spread |
|---|---|---|---|---|
| relay (transmission) | 0.38 | 0.98 | 0.21 | 3 ports in order |
| fly adders (senses), eye/flow | 0.50 | 0.92 | 0.67 | 6 (down the lean → level → steady chain) |
| fly adders, other inputs | 0.40-0.47 | 0.92-0.96 | 0.01-0.25 | 2-4 |
| scan hold (memory) | 0.013 | 1.00 | 0.80 | 1 |
| scan override (choice) | 0.63 | 0.98 | 0.03 | 1 |

- **No shelf board has a meeting that flips sign** (align ≥ 0.92 everywhere; a product has 0). Context only rescales a difference. This is L98 measured from outside, on four boards, without opening a cell.
- My prediction "adders and relay CD < 0.2" was wrong at the default range: CD 0.38-0.50, from saturation (align stays above 0.9). **The range sweep shows why:** with context inputs in ±0.1, ±0.25, ±0.5, ±0.8, the relay's CD is 0.05, 0.19, 0.38, 0.55 and the override's 0.10, 0.31, 0.63, 0.82. The same law as part 1: near rest, every world shares one difference; a busy background makes each world its own.
- The hold is the "copy yourself" rule of the 16 (affine and in place): CD 0.001-0.03 at every range, persistence 0.80, one port. Memory here is superposition that stays put.
- The override is a gate: AND-like (size depends on the other input, direction does not), local (one port, no persistence).

## What it suggests for senses, transmission and memory (proposals, not tested)

1. **Senses:** a motion or comparison sense needs a sign-flipping meeting, which no shelf part provides. AND localises only on a quiet background, and gates are the shelf's AND, so build the product from two gates on **ON and OFF channels**, each resting at 0 (a·b = gate(a, b⁺) − gate(a, b⁻)). This is how fly motion vision splits light increments and decrements (T4/T5); here it falls out of the quiet-background requirement. Test: two overrides on rectified inputs against the product calibration (target align near 0 with CD near 1, i.e. sign from b).
2. **Transmission:** a cord shares one difference across contexts only near rest (relay CD 0.05 at ±0.1). Shared cords carrying several wants (perpendicular channels) should keep each carrier small; crosstalk is the CD that grows with the background. Test: wave-relay crosstalk against background amplitude.
3. **Memory:** the shelf memory is the affine self-copy (exact, no gate). The universe adds a second kind: a gate on a quiet background keeps a difference where it was made as a small clock (AND's period-2 blinkers), with no dedicated hold. Test: does a ring of override gates at rest keep a one-tick nudge in place?

Not measured: torch-based shelf parts (bit ring, memory strip, beat learner); torch is not installed here. Decision (manager): consolidate; the ON/OFF product is the next experiment with the clearest payoff.
