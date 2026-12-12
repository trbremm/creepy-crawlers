# Lantern fly

## Prediction before run 1

I predicted two hungry captures with the simulator bearing, two successful sated hovers and zero quiet captures. The raw mirror-paired eye might combine the food with the steady light and miss the cluttered capture. A failed hunger switch would direct attention to the reaction, a failed oracle flight to movement, and a visual-only loss to the cue.

## Assembly

The supplied frozen five-adder board handles lean, level, steady, climb and turn. The pilot's handwritten `urge` is 1 immediately when hungry with a nonzero bearing and 0 immediately when either input disappears. It drives a normalized pursuit arrow of length 0.85. Handwritten velocity feedback, leaky integration of flow during hover and proportional height correction remain runtime scaffolds.

The simulator oracle supplied a unit horizontal food bearing in the heading frame. The visual reader inherits the same two-component cue port without access to target coordinates, simulator bearing or hunger. Run 1 used the supplied 1× mirror-paired shelf eye directly. The submitted reader instead uses circular geometry on the twelve columns. Signed first-harmonic differences at brightness transitions isolate the pulsing source. Four harmonics estimate common image rotation between transitions. The reader waits for an edge and expires its estimate after 0.22 s. No reader was trained and no training seeds were attempted.

## Development evidence

Exact command for each of three invocations was `node arena.cjs`. Each used the two supplied development scenes, checkpoints 1 and 3, opposite sides, different poses, pulse timings, contrasts, motion and disturbances. Only the second had clutter. The pilot stayed fixed.

| Run | Reader | Oracle hungry | Visual hungry | Quiet hungry | Visual-only |
|---|---|---|---|---|---|
| 1 | Shelf eye | 2/2 | 1/2 | 0/2 | 1/2 |
| 2 | Pulse geometry | 2/2 | 2/2 | 0/2 | 2/2 |
| 3 | Same geometry with development assertions | 2/2 | 2/2 | 0/2 | 2/2 |

Every arm in every run passed 2/2 sated flights and 4/4 safety checks. The shelf eye missed the cluttered hungry case. Pulse geometry recovered it. These were live closed-loop flights where movement changed subsequent images. The matched oracle and quiet results support disconnecting the oracle on these cases.

## Fixed checks and limits

Development assertions passed for the same nonzero cue with hunger off and on, cue removal with hunger held on, and hunger release. At rest the resulting pursuit drive switched immediately between zero and 0.85 times the unit cue. Straight wiring, one reflected column ordering, two reflections and physically swapped spot placements preserved forward response and urge while reversing lateral response for odd reflections. A fixed synthetic replay with a stronger steady spot and 0.5 rad common rotation over 60 ms stayed within 0.15 rad bearing error after acquisition. A steady-only replay stayed quiet for 300 ticks. Development assertions were removed from the submitted modules.

Head-plane bearings were used directly at the heading-plane port. Both visual captures succeeded without attitude correction, although the runner did not report separate projection errors. Large tilt, differential image motion, weak pulse changes or long intervals between edges could degrade tracking. The hidden twelve-scene qualification set was not evaluated.

