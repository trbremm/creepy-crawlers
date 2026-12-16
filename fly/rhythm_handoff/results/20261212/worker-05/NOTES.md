# Rhythm fly

## Reusable part

`cadence.cjs` is a deterministic, handwritten interval reader with private state. No training or learned weights were used. Its sole inputs are rising-edge events and elapsed seconds. It returns binary evidence in [0,1] each decision tick.

The reader retains the previous gap class, the length of the current alternating run, and the time since the last pulse. It separates short and long gaps at 98 ms, inside the supplied separation between the two ranges. Gaps outside 40–170 ms break the run. Three consecutive alternating gaps establish evidence. A repeated class restarts the count at one. Evidence holds between pulses and clears after 190 ms of silence.

Remembering only the latest interval would merge histories that need different decisions. For example, short-long-short and long-long-short end in the same class but only the first has three alternating gaps. The grouped sequence never reaches three alternating gaps at any phase. Requiring three gaps also keeps the shared prefix quiet and allows recognition after missing an initial edge.

## Live assembly

The sensor detects a rising edge from the summed change in retinal brightness, with a 30 ms refractory period. It calls the supplied cadence reader every tick, including while the animal is sated. The evidence multiplies the current bearing arrow. Forcing the port open therefore preserves the visual processing and changes only the rhythm decision.

The geometric visual scaffold uses the supplied Gaussian retinal geometry. A flash difference isolates the changing source from steady clutter. A three-column log fit estimates its initial angle, width and brightness. The first circular moment reacquires its angle at later flashes. A separate estimate of the steady source and damped least-squares updates track the peaks during the dim intervals. This compensates for changing retinal bearing during movement. The sensor uses observed columns exclusively and does not use the optional frozen eye.

The pilot selects pursuit only with hunger and a nonzero arrow. Flow feedback damps horizontal motion, with integrated flow correction while hovering. Height feedback holds the 0.20 m reference. The supplied motor board provides the underlying flight stabilization. The same pilot was used throughout all comparisons.

## Predictions and development log

All three invocations used `node arena.cjs` on the two supplied development scenes. No training seeds were tried. The public scenes include two board seeds, opposite sides, moving targets, delayed hunger and one steady distractor.

### Run 1

Predicted that the three-gap rule would separate fixed inputs and that holding a flash-relative bearing during yaw could cause a visual miss. The initial sensor held the circular moment of each flash difference between flashes.

Fixed food and reject each passed 2/2. Oracle food passed 2/2, visual food 1/2, open food 1/2 and quiet food 0/2. Oracle, visual and quiet rejected 2/2 each. Open rejected 0/2. Every arm passed both sated cases and all six safety checks. Both visual rejections were lost with the gate forced open.

This localized the observed gap to the visual path and motivated tracking the bearing between flashes while keeping the cadence and pilot fixed.

### Run 2

Predicted that fitting the retinal peaks continuously would recover both visual captures. Added tracking of target and steady background using the dim observations.

Fixed food and reject each passed 2/2. Oracle, visual and open food each passed 2/2. Quiet food passed 0/2. Oracle, visual and quiet rejected 2/2 each, open rejected 0/2. All sated and safety checks passed. Both matched rejections were lost with the gate forced open.

### Run 3

Predicted unchanged capture performance after replacing the initial amplitude approximation with a three-column log fit. Added development-only parallel readings of the direct, reflected and twice-reflected retinal streams. The check required equal forward components, reversal of lateral components after one reflection and restoration after two, within a combined tolerance of 1e-6. The scalar pulse sum and cadence classification are invariant under the column permutation.

The run exited successfully with no reflection mismatch. Fixed food and reject each passed 2/2. Oracle, visual and open food each passed 2/2. Quiet food passed 0/2. Oracle, visual and quiet rejected 2/2 each, open rejected 0/2. All four arms passed 2/2 sated and 6/6 safe. Both matched visual rejections were lost with the open gate.

The final sensor retains the direct reader from run 3 and removes the development-only duplicate readers and assertion. The reflection check exercised observed retinal streams. The public scenes have opposite physical sides but differ in other parameters, so they do not establish matched physical reflection symmetry.

## Remaining scaffolds and limits

The cadence reader supplies temporal memory and classification. A replacement should inherit the same pulse/dt port and demonstrate quiet shared prefixes, correct sustained evidence, release after silence, and matched live rejection losses when opened on fresh cases.

The handwritten sensor supplies edge extraction, clutter separation and bearing tracking. It assumes the published brightness ratio and retinal profile. A replacement should preserve edge timing and reflected bearing on fixed observations and maintain captures with the pilot and cadence frozen across fresh moving and cluttered scenes. Severe overlap or a mismatch between head and heading frames could degrade the geometric estimate.

The handwritten pilot supplies hunger gating, pursuit, hovering and altitude correction. A replacement should first match the perfect-cue and zero-cue controls, then preserve visual captures and the flight envelope under disturbances with the sensor frozen.

The renderer, flight dynamics and motor board remain supplied runtime components. The oracle, open and quiet arms are experimental controls. The development evidence covers two public scenes only. Hidden qualification has not been measured.
