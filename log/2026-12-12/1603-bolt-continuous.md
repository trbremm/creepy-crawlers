# What needs a memory after a bump?

Base 4ccc2fe0. [Retry prediction](1556-prediction-bolt-retry.md) · [Mid-roll prediction](1559-prediction-bolt-midroll.md) · [Arena](../../docs/bolt/index.html)

Tap above the nearest rock. Head-on contact no longer sends the pilot to a checkpoint. A brief retreat buys space. If the same rock blocks another attempt at the same target, the temporary memory exchanges the two flank waypoints. The place ring is written only on a retry. The longer-lived terrain map still predicts a blockage on another journey.

The most informative case is the stone at (.50,.85) with a second at (.75,.85) and target (.50,.49). The same pilot with a retreat reflex and no side history missed three times in 22 s. Exchanging the alternatives reached the goal in 3/3. Across three second-stone layouts by three seeds the counts were 6/9 and 9/9. These trials had no terrain layer. Only the within-approach history varied. One stone took no side history on nine trials. With the retreat reflex quiet, all six off-centre approaches slid free, and all three central ones stayed stuck. A touch alone need not mean a blocked route.

Contact removes inward normal movement and allows sliding. The simulator supplies the contact centre. Like the local bug experiment, the response accumulates lack of progress and uses a shelf number-to-angle twist with delayed pursuit. Here the frozen catalog checkpoint is nangle_s1, reading at 20 ms while contact persists. The ghost uses the scalar directly. The evidence scale, threshold, 13 cm retreat, flank positions and alternation are supplied rules. No training. The same ball, rig, recall object and queue lasted through each run. Each step in the stone suite was below 1 cm. The outer wall releases the twin's stop latch and the finite drive budget still applies. No guarantee for arbitrary enclosures.

## Mid-roll checks

The three buttons perturb the body only. The sensor port reads delayed gyro changes, lateral acceleration and encoder speed relative to the tracked pose at the matching tick. A brief, handwritten motor pulse enters the usual pace, calibration, delay and energy path. The current thresholds and pulse lengths are simulation settings. The brush fixture applies spin and drag. Natural glancing contact can also transfer tangential movement into spin.

With three sensor seeds and two intervention ticks, plus both sides for brush and nudge, all 30 disturbed rolls arrived in both conditions. Over the next second summed rim mismatch went down 4.2% on six slips, absolute yaw rate 5.0% on 12 brushes and sideways displacement 2.6% on 12 nudges. Every matched pair improved on its own measure. Six quiet controls had zero responses. Three natural slick crossings and three grazing stone contacts triggered the expected responses and left no warning. These are small closed-loop results, not evidence that the reflexes were learned.

Run node sphero/check-stones.mjs, node sphero/check-midroll.mjs, node sphero/check-terrain.mjs and node docs/catalog/twist_check.js. The course-recall, energy-pace and axis checks passed. Run python sphero/check-curved-browser.py with a served arena URL. Chrome checked the retreat, flank, memory recovery and all three disturbance buttons.
