# Rhythm fly

## Reusable part

`cadence.cjs` is a deterministic temporal classifier with private state. It takes only rising-edge events and elapsed time. There are no trained weights or external dependencies.

It classifies gaps of 45–86 ms as short and 110–161 ms as long, allowing a small margin around the published ranges. Three consecutive alternating intervals establish evidence of 1. A repeated interval restarts the count, an invalid interval clears it, and silence longer than 180 ms clears evidence.

The grouped sequence cannot contain three consecutive alternating intervals, including across cycle boundaries. The alternating sequence reaches the threshold after four observed rising edges. This also permits observation to begin at either phase of the rhythm. Evidence remains zero throughout the shared initial history.

## Sensor and pilot

The sensor uses geometric readout of the twelve retinal columns. A sufficiently large change in total brightness identifies a candidate edge. Subtracting the previous frame-to-frame change reduces interference from smoothly moving retinal features. The first circular harmonic of the residual estimates direction. Falling edges reverse the sign of that estimate, allowing both edges to refresh the bearing. Only rising edges enter the cadence reader.

The bearing expires after 180 ms and is multiplied by evidence from the supplied cadence port. Observation continues independently of hunger.

The pilot enables pursuit when hungry with a sufficiently strong cue. Forward and lateral gains are 0.88 and 0.60. The lower lateral gain limits turning while a bearing is held between flashes. Horizontal flow provides damping. During hover, a leaky integral of flow helps counter displacement. Proportional height feedback targets 0.20 m.

## Runtime scaffolds and limitations

The supplied retinal renderer, decision clock, hunger signal, height and local flow measurements, motor board, learned board adders, physics and capture mechanism remain necessary. The sensor uses the permitted geometric readout directly and does not require the shelf eye.

The bearing is held between detected edges and can become stale during rapid turns. The classifier assumes the published interval families and sufficiently detectable brightness transitions. Hidden-scene performance has not been measured.

## Development record

1. `node arena.cjs` — Initial implementation used first retinal differences and equal pursuit gains of 0.78. Fixed food and reject each passed 2/2. Oracle and visual each passed 2/2 food, 2/2 reject and 2/2 sated. Open passed 2/2 food, 0/2 reject and 2/2 sated. Quiet passed 0/2 food, 2/2 reject and 2/2 sated. All four modes were safe on 6/6 flights each. Both matched rejections were lost with the gate forced open.

2. `node arena.cjs` — Added subtraction of prior retinal motion for bearing estimation and changed pursuit gains to 0.88 forward and 0.60 lateral. Fixed food and reject each passed 2/2. Oracle and visual each passed 2/2 food, 2/2 reject and 2/2 sated. Open passed 2/2 food, 0/2 reject and 2/2 sated. Quiet passed 0/2 food, 2/2 reject and 2/2 sated. All four modes were safe on 6/6 flights each. Both matched rejections were lost with the gate forced open.

The submitted modules are the second tested implementation. Two development invocations were used. The public results support rhythm-dependent steering and hunger-dependent pursuit on the two supplied scenes, including the steady distractor case. They do not establish qualification on the twelve hidden scenes.
