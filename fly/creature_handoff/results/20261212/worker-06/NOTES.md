# Lantern fly

## Controller

The supplied body and frozen 1× five-adder board retain lean, level, steady, climb and turn control. The pilot gates pursuit with hunger, damps horizontal flow, integrates flow during hover to correct drift, and regulates height around 0.20 m. The hover integral resets during pursuit.

## Vision

The visual arm removes the simulator bearing. It calls the supplied mirror-paired 1× shelf eye every tick. Its learned arrow is unused in steering. The actual reader takes the signed first circular moment of successive brightness differences across the 12 columns at 30° intervals. A coherence threshold rejects changes with mixed signs from image motion. Both rising and falling pulse edges update the normalized bearing, which expires after 0.3 s. Differencing cancels the dark offset and suppresses steady clutter. No reader was trained.

The reader uses head-plane angles directly as heading-plane estimates. In trial 2 the oracle hunger-off times were 1.230 and 1.315 s, versus 1.231 and 1.323 s visually. The combined projection and reader errors had little effect on these captures. The projection error was not isolated separately.

## Runtime scaffolds

The simulator still supplies hunger, height, heading-frame flow, timing, retinal brightness, the frozen board and its stabilization senses. Neither controller accesses target coordinates, scene identifiers, or simulator state. Hover displacement is approximate because flow is integrated in the current heading frame.

## Development

Exact command for all three invocations: `node arena.cjs`.

The first trial established bearing pursuit and pulse differencing in both the clear and cluttered cases. The second increased pursuit gain, reduced pursuit damping, added hover drift correction and filtered pulse edges. Visual hunger-off times improved from 1.553 and 1.618 s to 1.231 and 1.323 s. The third verified the submitted controllers without diagnostic logging.

All three runs returned the same pass counts.

| Arm | Hungry | Cluttered hungry | Sated | Safe |
| --- | --- | --- | --- | --- |
| Oracle | 2/2 | 1/1 | 2/2 | 4/4 |
| Visual | 2/2 | 1/1 | 2/2 | 4/4 |
| Quiet | 0/2 | 0/1 | 2/2 | 4/4 |

Visual-only hungry passes were 2/2. Hidden-set qualification remains unverified.

