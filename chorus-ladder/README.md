# Round 2: a ladder of harmonics at one ratio

[Round 1](../chorus-criticality/README.md) · [Route](../pandora/chorus_ladder.py) · [Card](../mendel/chorus.py) · [Log](../log/2026-12-16/2325-overlapping-harmonics-do-not-hold-a-volume-at.md)

Owner, 2026-12-16 23:06-23:07 Amsterdam: *finding the right frame and/or space must be difficult, it must need a fundamental ratio/law (turtles all the way) ... this should emerge from the branching too ... the logical branching (turtles all the way down).*

## What ran

Same volume, world and reader as round 1, on fresh seeds 7-9 at 1,000, 4,000 and 16,000 points (`--test chorus_ladder`, 90 runs). The gain now follows three ladders at once, one per domain, each running from the domain's top down to its grain, with every level `ratio` finer than the one above:
- **space**: static waves from one body width down to two neighbour spacings, so bigger volumes hold more levels
- **time**: whole-volume beats from the switch period (1,500 ticks) down to 2 ticks
- **information**: the parity of the last 1, r, r², … bits, up to 8 bits. With ratio 2 these are the levels of a binary tree: 1, 2, 4 and 8 bits.

The three domains get equal weight. The ratios tried were the golden ratio, 2, e and 3, each at spreads 0.15 and 0.3, with the centre gain at 1.5. The volume's own branching was measured on the fixed arm in two ways:
- **activity branching**: exp(Lyapunov), how much a small disturbance grows per tick
- **logical branching**: the reader's r² for each older bit, which shows how many past bits the volume still keeps apart

## What happened

| Arm (mean ± sd, 3 seeds) | N = 1,000 | N = 4,000 | N = 16,000 |
|---|---:|---:|---:|
| fixed 1.5 | 16.62 ± 0.45 | 17.88 ± 0.42 | 17.42 ± 0.54 |
| ladder φ, .15 | 14.33 ± 0.26 | 15.54 ± 0.12 | 14.87 ± 0.42 |
| ladder 2, .15 | 14.48 ± 0.60 | 15.23 ± 0.22 | 15.32 ± 0.08 |
| ladder e, .15 | 14.38 ± 0.39 | 15.08 ± 0.33 | 15.03 ± 0.19 |
| ladder 3, .15 | 14.50 ± 0.52 | 15.43 ± 0.44 | 15.35 ± 0.13 |
| ladder 2, .3 | 11.54 ± 0.54 | 12.05 ± 0.22 | 12.17 ± 0.10 |
| moving moiré, .3 (round 1 kind) | 9.70 ± 0.25 | 9.84 ± 0.23 | 9.60 ± 0.34 |

- **No ratio stands out.** Ratios differ by 0.5 or less at every size and spread, within one seed's spread, and the best ratio changes with size (3 and 2 at 1k, φ at 4k, 3 and 2 at 16k).
- **A ladder across all three domains costs less than one moving moiré** at the same spread: 11.5–12.3 against 9.6–9.8 at spread .3, at every size. That holds at every ratio.
- **Steady gain still wins** by 2 or more at every size.

**The volume's own branching is the same at every size.** Activity branching of the fixed volume in the quiet world is 0.987, 0.990 and 0.994 at 1k, 4k and 16k, just under 1. The volume parks itself there through saturation. The reader recovers each of the last 4 bits almost perfectly (r² ≥ 0.97). r² falls through 0.5 at a delay of 9 bits at all three sizes. Total memory is 11.3, 12.2 and 11.7 bits. So the volume keeps about 2⁸ to 2⁹ histories apart, whatever its size. The local rule sets that horizon, not the size of the volume. The reader reads 300 points at every size, but the memory it finds (about 12) is far below what 300 points could hold. If a fundamental ratio is there, it is this horizon. It is set by the gain and the neighbourhood, not by a harmonic we chose.

## Replay

```
python -m pandora grow "finding the right frame and/or space must be difficult, it must need a fundamental ratio/law (turtles all the way)" --body Frankenbolt --test chorus_ladder --out my-ladder
python -m pandora verify chorus-ladder
```
