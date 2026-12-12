# Rhythm fly

## Reusable part

`cadence.cjs` implements a deterministic local rhythm reader. There are no trained weights or training seeds. Its only inputs are a rising-edge boolean and elapsed seconds. It emits binary evidence at every decision tick.

The reader remembers the previous interval class, elapsed time since the last edge and a saturated count of consecutive alternating intervals. It recognizes short intervals from 40 to 92 ms and long intervals from 104 to 174 ms, allowing timing margin around the published ranges. An invalid interval clears the count. Repeating a class starts a new run at one. Three consecutive alternating intervals open the gate. Evidence persists between edges and clears after 190 ms of silence.

The distinction is interval order. A mean interval merges histories that require different responses. Retaining the last class lets the next edge distinguish a repeat from a change. Retaining the run length prevents a single change at the boundary between groups from opening the gate. Neither cyclic ordering of three alternating intervals occurs in the repeating grouped signal. The first edge and first shared short interval therefore remain quiet. Clean food reaches evidence one on its fourth observed edge.

## Live assembly and scaffolds

The supplied renderer generates the retinal columns. The handwritten sensor uses consecutive brightness differences to suppress a steady distractor. A signed total brightness change above 0.055 and directional magnitude above 0.04 identify an edge. A 25 ms refractory period suppresses duplicate rising events. The circular first moment of changes with matching sign estimates the bearing on both rising and falling edges. The sensor holds this arrow between edges and multiplies it by the supplied cadence evidence. It continues observing before hunger begins. Geometric readout is used without the optional shelf eye.

The handwritten pilot converts a recognized cue and hunger into pursuit. During hover it damps local flow and integrates a bounded trim. Height feedback targets 0.20 m. The supplied motor board provides the remaining stabilization and actuator control. The controller reads only the documented ports and private state.

The cadence rule, optical extraction and pilot are runtime scaffolds. A replacement rhythm reader should inherit the pulse and dt port and reproduce prefix silence, sustained classification and release on fresh fixed streams, then preserve matched closed-gate performance and open-gate losses with the other parts frozen. A replacement optical reader should preserve edge timing and mirrored bearing on matched retinal recordings, including moving clutter, then retain captures with the same cadence and pilot. A replacement pilot should inherit the cue, hunger, height, flow and dt port and preserve oracle capture, quiet hover, hunger gating and the flight envelope across fresh body trials.

## Development log

All three invocations used `node arena.cjs` on the two supplied development scenes. The pilot control law stayed fixed across all comparisons.

### Run 1

Prediction before running was that the three-interval rule would pass fixed replay. The most likely first failure was a stale bearing during yaw in the cluttered approach. An oracle capture paired with a visual miss would direct the next experiment toward optical tracking. Opening the rhythm gate was expected to lose both rejections.

Fixed replay passed 2/2 food and 2/2 reject. The predicted visual miss did not occur.

| Arm | Food | Reject | Sated | Safe |
| --- | ---: | ---: | ---: | ---: |
| Oracle | 2/2 | 2/2 | 2/2 | 6/6 |
| Visual | 2/2 | 2/2 | 2/2 | 6/6 |
| Open | 2/2 | 0/2 | 2/2 | 6/6 |
| Quiet | 0/2 | 2/2 | 2/2 | 6/6 |

Both matched rejections were lost with the gate forced open. The zero cue lost both food captures.

### Run 2

Temporary pilot logging checked pursuit time, integrated flow magnitude and height error. The prediction was roughly one second of pursuit, with a longer approach possible in clutter. Limited hover or time margin would have justified revisiting the pilot.

All replay and flight counts repeated. Visual pursuit lasted 0.733 and 0.847 seconds, compared with 0.721 and 0.838 seconds for the oracle. Visual hunger fell at 1.402 and 1.605 seconds following capture. Integrated horizontal speed on idle-only flights gave path lengths of approximately 2.70 and 1.39 cm. The largest logged height error rounded to 0.0003 m. These observations supported keeping the pilot unchanged.

### Run 3

Temporary mirror checks ran independent straight, once-reflected and twice-reflected readers on every supplied visual and open-gate retinal stream. The prediction was unchanged pulse events and evidence, invariant forward bearing and reversed lateral bearing after one reflection, with both components restored after two.

All assertions passed with a vector tolerance of 1e-10. All replay and flight counts repeated, including two matched rejections lost with the gate open. This checks retinal reflection on recorded live inputs. It does not establish exact symmetry of independently simulated mirrored bodies. The two public scenes exercise opposite physical sides with other scene parameters also varying.

## Limits and submission

The submitted modules restore the original tested control implementation without development logging or mirror instrumentation. The held retinal arrow approximates a heading-frame bearing during body tilt and rotation. Rapid motion, missed flashes or changes outside the tested contrast range could degrade it. The cadence rule assumes the specified separated interval ranges and sufficiently reliable edge extraction. All reported measurements come from two public scenes and their fixed replays. The twelve-scene hidden qualification remains unverified.
