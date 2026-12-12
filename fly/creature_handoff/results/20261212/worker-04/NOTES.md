# Lantern fly

## Prediction before run 1

I expected two oracle catches, two visual catches and zero quiet catches, with stable sated hover. Pulse edges should separate food from steady illumination. An incorrect urge would direct investigation toward the reaction, poor oracle performance toward movement, and visual misses with successful oracle pursuit toward the reader.

## Assembly

The frozen 1× five-adder board supplies lean, level, steady, climb and turn control. I used the twelve-column ring geometry directly. No new reader was trained and no training seeds were attempted. The shelf mirror-paired Eye is unused.

The simulator oracle supplied a unit horizontal heading-frame bearing each tick. The visual reader inherits that two-component cue port with the oracle disconnected. Signed temporal differences isolate pulse edges. A circular first moment estimates bearing, and changes in a local log-brightness quadratic transport it between edges. The estimate expires after 220 ms without a pulse.

Handwritten runtime scaffolds remain for pulse detection, bearing memory and interpolation, hunger gating, flow-based hover anchoring and altitude feedback. The observable reaction returns urge 1 immediately for hunger with a nonquiet cue and 0 immediately otherwise. Direction remains separate. Pursuit releases the hover anchor. The local flow integral approximates displacement during hover and does not compensate for yaw. Neither controller receives scene identifiers or world coordinates.

## Fixed checks

Run 2 tested the gate with both lateral signs, hunger on and off, and quiet input. All assertions passed. A synthetic pulsing source with steady clutter produced straight (0.76646, 0.64229), one mirror seam (0.76646, -0.64229), two seams (0.76646, 0.64229), and physically swapped sources (0.76646, -0.64229). Forward and urge were invariant under reflection. These checks preceded the final change from absolute peak interpolation to differential tracking.

## Live development

Exact command for each of three invocations was `node arena.cjs`. All three produced the same pass counts on the two public scenes, using checkpoints 1 and 3, opposite sides, different wake times, drift, contrast, pulse timing and one steady distractor.

| Arm | Hungry | Cluttered hungry | Sated | Safe |
|---|---:|---:|---:|---:|
| Oracle | 2/2 | 1/1 | 2/2 | 4/4 |
| Visual | 2/2 | 1/1 | 2/2 | 4/4 |
| Quiet | 0/2 | 0/1 | 2/2 | 4/4 |

Visual-only hungry passes were 2/2 in every run. Pilot behavior stayed frozen throughout.

Run 1 held the bearing between pulses. Run 2 interpolated the absolute local peak, improving hungry tracking but increasing mean cluttered sated disagreement with the next pulse from 2.76° to 3.92°. That suggested contamination by steady light. Run 3 used only changes in the local peak. Mean held versus tracked disagreement was 1.34° versus 0.09° and 2.22° versus 0.75° in hungry flights, and 1.31° versus 0.11° and 2.76° versus 1.58° in sated flights. Peak tracked disagreement still reached 18.57° in cluttered hover. These are live next-edge comparisons, not ground-truth angular errors.

Oracle hunger durations were 844 and 822 ms. Visual durations were 844 and 823 ms. This supports using the head-plane estimate directly at the heading port for these flights without an explicit tilt transform. Steering changes subsequent images, so the timing comparison does not establish exact frame equivalence.

The submitted controllers retain run 3 behavior with diagnostic logging removed. The public cases support disconnecting the oracle. Hidden qualification remains unverified.

