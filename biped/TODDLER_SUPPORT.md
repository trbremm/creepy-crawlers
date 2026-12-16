# The toddler's support sense

The first balance question is whether a toddler can feel a change in support before a useful brace has to begin. Two soles can still register contact while the load moves from one foot to the other. The toddler senses local pressure, body movement and its own outgoing motor activity. It needs to remain supported long enough to make progress toward its current goal. The candidate reaction is an urge to recover support. The body then chooses and learns how to express the urge through ankle, hip, step or hand support as those skills become available.

## Pressure cue and reaction ports

| Port | Quantity | Evidence and replacement |
|---|---|---|
| Each support patch's outgoing field arrow | Positive local pressure in both coordinates, at a proposed 20 ms sensory tick, with the same unit on both sides | Live simulated palm and broad knee-region touch readings match independent floor force on the margin rig. The reader exposes local newtons without a contact query. Side, region and consumer timing still need checking in the assembled path. |
| Paired pressure field arrow | Signed left-minus-right support load in x and combined load in y | One right-patch reflection feeds a frozen field arrow adder. The bench passed 8/9 draws at 1× and 2×, 9/9 at 3× and 4/9 at ½×. On palm/sole pilot force captures at 1×–3×, the median draw called 61 of 62 whole-pair unloads within 60 ms. These were fixed-input checks. |
| Local movement and outgoing command | Named joint positions and rates, head gyro and specific force, and outgoing commands in joint-local frames | Existing body ports supply prototype inputs. The shelf relay map transmits channels independently and lost most clean gyro evidence 0.6 s after a movement in its isolated replay. Its evidence is suitable for immediate queries with a measured delay. |
| Recover-support urge | Nonnegative strength, with side information carried at the pressure and movement ports | Open toddler mini school. Use matched cue and need conditions, catchable and uncatchable poses, and visible release. A frozen downstream part should show less useful recovery when only this urge is neutralized under otherwise matched conditions. |

The oriented join preserves common pressure and reverses the signed imbalance under physical side swap. A map that keeps only that imbalance merges a well-supported weight shift and a partially unloaded shift with a different total pressure. Even both coordinates may merge an accidental unload and the expected unload of an intended step. An outgoing command copy can provide a basis for a prediction only if it precedes the difference and the learnt prediction can generalize to fresh starts.

## Four-point support before standing

Start the live work in a low pose with hands and feet or hands and knees supporting the toddler. Connect two copies of the pressure join, one per support pair. Hand and knee patches inherit the same positive pressure port as sole patches. Keep the two pairs' arrows separately addressable. During a whole-body left/right swap, each pair's x reverses and each y stays invariant. Compare straight, one seam and two seams in each pair, then swap physical sides in the whole rig. A fore/hind port swap should exchange the two output arrows in a fixture. The arms and legs keep their own movement options in the live comparison.

A whole-body total and left/right imbalance would merge equal split diagonals. Loading left hand and right knee by .35 each and the other patches by .15 each gives the same global readings as switching diagonals. The front and rear signed imbalances distinguish the cases and expose which supports are carrying the reaction. Compare deliberate and perturbed shifts across these matched diagonals, then see whether preserving the two pairs helps the urge reach the body early enough. Maintain the named pressure ports as hands lift during transitions toward upright stance.

The wide MuJoCo-local palm and knee-region zones now supply live force
samples. They preserve separate thigh and shin readings as load moves
between those surfaces. Pressure across the rear pair can use both
readings. Pressure alone gives the same answer on a raised platform and
the floor when local contact conditions match. The surface identity and
whether it will remain a usable support need other cues.
[Live touch calibration](../log/2026-12-12/1035-local-touch-zones-separate-pressure-pickup-from.md).

In the hands-and-knees rig, a short handwritten spine-roll response to
the joined local pressure reduced peak side displacement by about 25%
on both small shove magnitudes. The initially predicted sign increased
displacement. The low-level posture and preload were the same in
every arm. This gives a causal reference for the narrow brace
movement before asking an urge to select it. The frozen oriented adder
subsequently reduced peak displacement from 4.43 to 3.38 mm at the
5%-body-weight shove. Delaying the exact cue by one tick gave 3.42 mm.
Those are three fresh starts plus their three reflections. The exact
reference and learned cue share the same fixed correction, joint servo
and preload.
[Reference intervention](../log/2026-12-12/1037-causal-pressure-to-roll-test-in-the-toddler.md) ·
[Frozen cue in the live brace](../log/2026-12-12/1040-frozen-local-pressure-join-braces-the-live.md).

For matched planned shifts and external shoves, the outgoing trunk motor
command preceded the detectable pressure change by one 20 ms tick in
all six held-out planned trials. Head rotation followed pressure for
both causes. A small difference in pressure still separated the clean
examples. When shoves arrived during the planned shift, a pressure
expectation based on prior motor output caught six mild shoves missed by
a calibrated pressure threshold. Both signals caught the four cases
that unloaded a patch 60 ms before the contact loss. Compare the
signals during a mechanically catchable loss before schooling the urge.
[Motor cue comparison](../log/2026-12-12/1042-motor-copy-precedes-a-matched-planned-toddler.md) ·
[Concurrent-shove replay](../log/2026-12-12/1045-motor-based-expectation-exposes-concurrent.md).

The local touch probe gives separate thigh and shin readings at each knee. In the margin rig, 60 mm zones caught all supported samples. A 20 mm zone missed 10% of supported rear samples, with no shin pickup. Broad local pressure was unchanged when identical contact came from a raised platform. Keep the two body-local signals available, and ask movement and intention ports to resolve differences a load sensor cannot see. [Live simulated touch results](../log/2026-12-12/1035-local-touch-zones-separate-pressure-pickup-from.md)

In a closed-loop check of small lateral shoves on the loaded margin rig, the hand-written pressure-to-spine roll rule helped only after reversing the proposed sign. At .05 body weights, median peak lateral displacement was 4.44 mm with no pressure action, 5.56 mm with the proposed sign and 3.35 mm with the reversed sign. Every body stayed on its four contacts. This narrows the movement available under the fixture preload. A cue that reverses under a side swap does not determine the action sign without the body's consequences. [Live causal roll results](../log/2026-12-12/1037-causal-pressure-to-roll-test-in-the-toddler.md)

A frozen, mirrored field join subsequently drove the same roll target from local touch, on new .05 body-weight shoves. Median lateral displacement was 4.434 mm with the cue off, 3.312 mm with exact present-tick pressure, 3.416 mm with exact one-tick delayed pressure and 3.384 mm with the frozen shelf cue. The pose, preload and pressure-to-roll gain still came from the fixture. The frozen join's good behavior on small sway supplies a pressure cue for the next reaction experiment. [Live frozen pressure join results](../log/2026-12-12/1040-frozen-local-pressure-join-braces-the-live.md)

## First live comparisons

1. Record local pressure patches, vestibular, named joint readings and outgoing commands around matched balanced holds, slow intended transfers, and accidental unloading. Begin in four-point support and repeat on the soles as upright support becomes mechanically viable. Include mirrored physical sides and trials with all supporting contact bits still high. A fixture may constrain the pose or apply a shove. Its state remains on the scoring side of the board.
2. Compare raw patches with the frozen one-seam adder and constant input. Measure sign, magnitude, release, side-swap error and delivery time against the last mechanically catchable moment for the actual toddler body. Keep any shape or sensor choices out of fresh worlds reserved for the final test. If the total/imbalance port merges recoverable and failed trials, check heel/toe pressure distribution, joint rates, outgoing motor copy and retention before schooling a reaction.
3. Use a fixed test intervention behind the existing named torque inputs to measure which brace movements can change a live body's next sensing and support. This actuator diagnostic supplies baseline actuation for the narrow skill and retires when the learned/geometric body part can use the same inputs in fresh rolls and side swaps. Use these reachability tests to separate failed sensing from a missing movement before introducing the urge.
4. In the toddler mini school, independently vary sensed perturbation and need to recover support. Once both actuation and sensing pass, ask whether the urge rises early enough on catchable losses, stays low on safe intended shifts, and releases when support returns. Keep state and morphology fixed while diagnosing a link. The developmental comparison inherits the same ports and learned states, with any pressure calibration learned from the animal's continuing sensory traffic.

[Synthetic replay source](toddler_support_replay.py) · [Prediction and controls](../log/2026-12-12/1018-prediction-for-the-toddler-sole-pressure-mirror.md) · [Synthetic results](../log/2026-12-12/1020-frozen-adder-preserves-toddler-sole-pressure.md) · [Captured-load replay source](toddler_captured_pressure_replay.py) · [Captured-load results](../log/2026-12-12/1031-frozen-pressure-readout-on-captured-four-point.md) · [Vestibular replay](../log/2026-12-11/2151-tilt-acceleration-ambiguity-in-relay-volumes.md)
