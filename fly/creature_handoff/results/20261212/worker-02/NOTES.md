# Lantern fly

## Prediction before the first run

I expected two hungry oracle captures, two sated hovers and no quiet captures. The reaction should have unit magnitude immediately with hunger and a nonzero cue, and zero on either release. A failure there would point to the reaction gate. Oracle misses with a correct gate would point to movement. I expected the raw shelf eye to work with one light but risk steering between lights in clutter. Visual losses with a successful oracle would motivate a pulse-based geometric reader.

## Assembly

The frozen five-adder board supplies lean, level, steady, climb and turn. The handwritten `urge` function supplies the hunger-conditioned unit pursuit arrow. Flow damping, integrated local flow during hover and proportional altitude correction are handwritten runtime scaffolds. The hover integrator resets during pursuit.

The oracle supplied a unit horizontal heading-frame bearing at each 1 ms controller tick. The visual reader inherits that two-component cue port and removes all direct food-position information. The pilot receives neither retina nor mode information.

Run 1 used the supplied 1× mirror-paired shelf eye through `makeEye().step(ring)`. Its clutter miss motivated replacing it with geometric pulse detection. The submitted reader projects signed brightness changes onto the twelve 30-degree column directions. Both rising and falling transitions give the same oriented food bearing. A weighted local brightness-gradient fit tracks angular movement between transitions. An estimate expires after 240 ms without a new transition. These operations are handwritten scaffolds. No reader was trained and no training seeds were attempted.

The reader uses head-plane angles as an approximation to heading-plane bearing. The live comparisons found no remaining capture loss on the two development cases with the pulse reader. They do not isolate tilt-induced angular error or establish equivalence under stronger tilt.

## Fixed checks

Run 3 included development-only assertions, removed from the submitted modules. With cue (0.6, 0.8), changing hunger from zero to one produced the unit arrow and removing hunger or cue produced zero. Mirroring reversed lateral urge and preserved forward urge and magnitude.

Fixed retinal sequences used starting angles 0.38, 1.14 and 3.11 radians, a moving steady lamp and both pulse transitions. Straight wiring, one reflected column order, two reflections and independently swapped physical light sides agreed within 1e-8 under the expected lateral sign change. Bearing error stayed within 0.1 rad after pulse onset. All assertions passed. These were synthetic replays independent of body motion.

## Live development results

Exact command for each of three invocations was `node arena.cjs`. The pilot stayed frozen throughout. Live steering changed subsequent retinal images. The two public scenes used checkpoints 1 and 3, opposite sides, different pulse timing, contrast, hunger onset and disturbances, with clutter in the second scene.

| Run | Reader | Oracle hungry | Visual hungry | Quiet hungry | Visual-only |
| --- | --- | --- | --- | --- | --- |
| 1 | Shelf eye | 2/2 | 1/2 | 0/2 | 1/2 |
| 2 | Pulse geometry | 2/2 | 2/2 | 0/2 | 2/2 |
| 3 | Pulse geometry plus fixed checks | 2/2 | 2/2 | 0/2 | 2/2 |

Every arm in every run passed 2/2 sated flights and 4/4 safety checks. The shelf eye missed the cluttered hungry case. The replacement captured it in both subsequent runs. Matching oracle captures while quiet failed supports disconnecting the oracle on these cases. The hidden twelve-scene qualification remains unverified.

