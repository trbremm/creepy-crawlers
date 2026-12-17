# What does the pulse buy him?

Start 3f154a79. The owner wants open-ended exploration of the free swimmer. Follow up on whether the observed pulse helps him swim efficiently.

Prediction before testing. If aligned arm pulses help the jet, shifting arm commands half a beat relative to thrust should reduce progress per unit of reserve. A rival is that the jet does most of the useful work and the arms largely spend energy. Hold the tape of jet and steering commands fixed and compare with quiet motors, then remove the jet. Start at rest in empty water to exclude coasting, food contact and meals. Report model cost separately from motion.

Lookup and reuse. Swimming efficiency phase returned no matching shelf job. Reuse Sea and its existing effort meter, the unmodified colony birth and the 8 to 16 second pulse window. Intervenability means checking exact replay before spending the same commands in a different order. No new controller.

Second prediction after seeing the first replay. The mantle travels 2.4 cm net without a jet but the arms carry mass. I suspect this overstates travel. Compare the mantle with MuJoCo's subtree centre of mass at the same tick, and after relaxing. In zero fluid the mass centre should hardly move even as the head shifts. Lookup for centre of mass propulsion found no shelf job. Use subtree_com for the mantle and descendants, excluding food.

## From a live swim to a mechanical replay

Run `node kraken/stroke.mjs` from root on Node 22. [Script](../../kraken/stroke.mjs) and [raw results](../../kraken/results/stroke.json). Record commands for ticks 401 through 800 in [the movie swim](../../kraken/results/free-swim.mp4). Restore the 8 s checkpoint and deliver those commands in the original lagoon. Positions, velocities and reserve at 16 s matched exactly. Only the original recording uses live sensory feedback. Comparisons drive the unchanged mechanics directly and make no claim about how a live brain would compensate.

For each comparison start from the same straight arms at rest and replay those eight seconds once. Food contact and feeding are disabled. The contact count is checked and power remains unrestricted. The original, delayed and passive cases get identical thrust and steering at every tick. Delay rotates all arm torques by 13 ticks with wraparound, about half the observed cycle. Adhesion has no purchase. The mean torque control fixes each actuator at its own temporal average. The steady jet uses the time average of the two force components in body coordinates, including the corresponding yaw torque. It preserves the integrated body-frame vector, not the world-frame trajectory. Cyclically rotate the whole tape by 0, 7, 13 and 20 ticks to vary initial phase. These are four views of one swimmer.

## My timing prediction failed

| First phase | Net mouth displacement, m | Reserve spent | Metres per reserve |
|---|---:|---:|---:|
| Original | 5.280 | .06200 | 85.2 |
| Delay arm motors | 5.284 | .06185 | 85.4 |
| Passive arms | 5.241 | .01601 | 327.4 |
| Constant mean arm torque | 5.284 | .02715 | 194.6 |
| Arms alone | .024 | .05802 | .42 |
| Steady jet and active arms | 5.431 | .06208 | 87.5 |
| Steady jet and constant mean torque | 5.434 | .02663 | 204.1 |
| All drives off | 0 | .01200 | 0 |

Delaying arms changed metres per reserve between -0.59% and +0.31%. The steady jet won on distance for two of four starts. The ordering is sensitive to where the tape begins. Passive arms covered over 99% of original net mouth displacement at every start and spent 25.8 to 26.0% of its reserve cost. In the first replay the head traced .167 m with arms alone and ended only .024 m away.

The reserve meter is supplied. It charges .012 for eight seconds plus .00007 times the sum of absolute joint work and .4 times summed jet commands. For the first original replay this gives .0460 for arms and .0040 for the jet. It omits isometric effort and has no calibrated jet efficiency. Do not equate this with metabolic efficiency or infer that the animal should silence its arms. They could affect sensing, turns, feeding or the production of the pulse itself.

## Where did those centimetres go?

Track the centre of mass of the mantle subtree, including all arms. With no jet, its first shift was +0.36 mm along the starting axis and +4.33 mm transverse, 4.35 mm net. Across the four starts the shifts were 4.26 to 4.36 mm net. After six more unpowered seconds the first net shift was 6.55 mm. With viscosity and density both set to zero, the same arms moved the mouth 25.13 mm but shifted the mass centre just 0.15 mm. There is numerical drift, so treat tiny forward changes cautiously. Most of the apparent reach reflects changes in shape.

With the jet, whole-body displacement at the first start was 5.185 m with active arms and 5.166 m with passive arms. The passive case retained over 99.6% of the mass-centre displacement at all four starts. Constant mean torque narrowly exceeded the original on this measure in all four cases. This weakens a propulsion explanation for the oscillating torque in this specific replay.

Next question. The jet does the travelling on tape, but can the live brain still generate that tape without the arms? Dampen only delivered torque while leaving the brain connected, then distinguish sensory feedback from reduced effort and reserve spending. Also open from the earlier pulse study is the failed reconnection. Swap brain history and physical state independently. Keep the 3f154a79 swimmer as reference.

## Put feedback back

Prediction for the live test. Quieting delivered arm torque may weaken the pulse despite its low propulsive value. Replaying only the old joint angles, joint speeds and turn signal should restore the beat better than replaying only the effort and reserve readings if the missing movement is what matters. A full input replay must reproduce every original command before the torque limit.

Run `node kraken/quiet.mjs`. [Live probe](../../kraken/quiet.mjs) and [per-tick jet commands](../../kraken/results/quiet.json). Begin in the original lagoon at 8 s, swimming with momentum. Change only delivered joint motor torque for the live interventions, keeping suction and jet active. The brain still sends torque requests. The other comparisons replace named senses with time-aligned samples from the normal animal. Those replacements carry the original rhythm and cannot demonstrate autonomous recovery. Check all requested commands in the full replay against the original before scaling the delivered torque.

| Eight seconds from the same moving start | Whole-body net m | Gross reserve spent | Jet amplitude at 1.875 Hz |
|---|---:|---:|---:|
| Unchanged | 9.092 | .09977 | .37589 |
| Half arm motor torque | 8.886 | .03931 | .01224 |
| Zero arm motor torque | 9.153 | .02414 | .03918 |
| Zero, replay motion | 9.240 | .02400 | .02531 |
| Zero, replay effort and depletion | 8.742 | .02616 | .05890 |
| Zero, replay all five signals | 8.983 | .02635 | .37153 |
| Zero, replay every input | 9.007 | .02642 | .37589 |

No meals. Contacts persisted. The earlier energy comparison excluded suction loads, whereas here the original effort meter can include them. Compare within each experiment. The live comparison is a single checkpoint, not a result about long-term foraging. The strongest 1 to 3 Hz component with quiet arm motors was about .040. Replaying only cost signals produced a different strong peak at 1.125 Hz. Replaying movement alone failed the prediction. Replaying both recovered 98.8% of the original frequency component.

Separating energy signals changed the interpretation. Motion plus effort gave .36521 (97.2%). Motion plus depletion gave .03353 (8.9%). Effort alone gave .05950. Turn plus effort gave .18796. This concerns the *output* at the original frequency. The effort receptor is cell 27 and contributes directly to the absolute difference from cell 25 used to read the jet. Effort includes a term from the last jet command. The experiment cannot yet separate a driven readout from a reorganized internal rhythm.

**Next experiment to try.** Hold the returning samples fixed but separate cell 27's two roles. Measure activity of cells 25, 28 and 4 and the arm commands as well as the jet, both with and without the effort tape. Compare the original with a delayed or phase-scrambled effort trace, checking whether it simply writes pulses onto the jet. A stronger control is to release the replay and see what outlasts it. Keep the fixed-input, active body and release results separate.
