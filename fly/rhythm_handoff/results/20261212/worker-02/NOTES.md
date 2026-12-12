# Rhythm fly

## Reusable part

`cadence.cjs` is a deterministic, handwritten temporal recognizer. Each instance receives a rising-edge boolean and elapsed seconds per decision tick. It returns binary evidence in [0,1]. It has no spatial, motivational or motor inputs. There are no learned weights or training seeds.

The state consists of elapsed time since the last edge, the preceding gap class and a saturated count of consecutively alternating gaps. Valid gaps are 40–170 ms, split at 98 ms between the published short and long ranges. An invalid gap clears the count. Repeating a class starts a new run at one. Three alternating gaps open the gate. Evidence holds between edges and resets after 180 ms of silence.

The shared initial short interval leaves the count at one. Food reaches three on short–long–short. Every three consecutive gaps of the grouped signal contain a repeated class, so its count cannot reach three with correctly observed edges. A mean interval would merge histories that require different decisions. Keeping the last class and run length preserves that distinction. The timing margin accommodates tick quantization.

## Live assembly

The sensor takes first differences of the twelve brightness columns. A positive change in total brightness with a sufficiently strong first circular moment supplies an onset, subject to a 30 ms refractory period. This suppresses steady illumination and counts one event per flash. The reversed difference at a plausible falling edge refreshes direction without advancing cadence. The sensor calls the supplied cadence reader every tick and multiplies the direction by its evidence.

The geometric bearing readout uses cosine and sine projections. Reflecting column i to (12-i) modulo 12 preserves total change, forward projection, moment magnitude and event timing while reversing the lateral projection. The angular prediction is odd in bearing, so a second reflection restores the original arrow. This is an algebraic symmetry check. The two development scenes use opposite sides, but they are not an otherwise identical physical mirror pair.

Between observations the bearing estimate anticipates heading alignment using exponential decay of the half-angle tangent at 13 per second. It expires after 190 ms without a new onset. This is an approximation because the sensor cannot observe head tilt, yaw rate or hunger. Motion of the distractor across the retina can also contaminate the difference signal.

The pilot enables pursuit only for hunger and a cue magnitude above 0.5. It applies the same rule to both horizontal axes. During hover it damps velocity and integrates local flow into a bounded correction. During pursuit it freezes that correction and applies 0.79 times the cue. Proportional height feedback targets 0.20 m. The supplied motor board performs stabilization and wing control.

## Development log

### Run 1 — `node arena.cjs`

Prediction before testing was that the cadence rule would separate fixed inputs, with stale steering during long gaps the likeliest live failure. The first sensor held the rising-edge bearing until the next onset. A visual miss with successful oracle flight and fixed replay would have directed work toward bearing updates.

Fixed food and reject both passed 2/2. Oracle and visual each passed 2/2 food, 2/2 reject and 2/2 sated. Open passed 2/2 food, 0/2 reject and 2/2 sated. Quiet passed 0/2 food, 2/2 reject and 2/2 sated. Every arm was safe in 6/6 flights. Both matched rejections were lost with the gate open. The predicted live miss did not occur.

### Run 2 — `node arena.cjs`

Kept cadence and pilot fixed. Added falling-edge bearing refresh and between-edge alignment prediction to reduce the risk of steering past the target during long intervals. Predicted preservation of the public passes. A new visual miss would have favored the first sensor.

Fixed food and reject again passed 2/2 each. Oracle and visual each passed 2/2 food, 2/2 reject and 2/2 sated. Open passed 2/2 food, 0/2 reject and 2/2 sated. Quiet passed 0/2 food, 2/2 reject and 2/2 sated. All four arms were safe in 6/6 flights. Both matched rejections were lost with the gate open.

Submitted the second implementation. The public results establish preservation of performance under the change, without demonstrating an improvement over the first sensor. Two development invocations were used. Hidden qualification remains unverified.

## Evidence and remaining scaffolds

The isolated passes support shared-prefix restraint, sustained discrimination and release under the runner's timing checks. The live open-gate comparison supports a causal role for cadence in rejection. Quiet flights establish that the pilot did not capture food without directional drive. Sated flights test hunger gating independently of recognition.

The cadence rule itself is a reusable handwritten scaffold. A replacement inherits the edge-and-dt to evidence port and should reproduce prefix restraint, formation, sustained rejection and silence release on fresh streams before matched live tests with frozen neighbors.

The retinal difference detector and geometric bearing predictor are runtime scaffolds. The permitted geometric readout bypasses the shelf eye. A replacement should preserve onset precision and mirrored bearing on matched moving and cluttered retinal histories, then preserve capture, rejection and safety with cadence and pilot frozen.

The handwritten pilot supplies hunger gating, hover correction and pursuit through the three-component drive port. A replacement should first pass matched oracle and quiet flights, including delayed hunger and disturbances, then retain the visual and open-gate comparisons. The supplied renderer, hunger signal, height and flow observations, physics and motor board remain external runtime supports. No controller reads simulator internals or evaluation mode.

