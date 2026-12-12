## BOLT motor volume

Prediction before running. A locally wired two-ring motor volume should learn direct signed motor outputs from the raw BOLT action-trial teacher. Its runtime receives only delayed telemetry, the relative goal, a copy of the previous issued command and link timings. Use a fast ring for the current field and a slower ring for recent movement. Compare a recurrent ring with a reset-each-tick control at identical point and link budgets, using seeds 11, 29 and 47. Hold out target vectors, asymmetric timing, low grip and late target changes. Also check ½× and 2× density with angular jitter. A useful pilot should settle in at least 75% of unseen nominal routes; a shelf candidate must additionally show consistent transfer across starts. Keep wall and completion scoring outside the learned control path.

The frozen action-trial controller provides labels offline. Use the existing raw motor body, preserve separate effort and work measurements, and report any failure to turn testing success into safe hardware conclusions.

### First school

The teacher settled all 72 training episodes (15,795 frames). Trained three seeds in each arm for 540 batches on CPU. The final training RMSE was 0.076–0.080 normalized motor units for recurrent rings and 0.072–0.074 for reset rings.

The held-out bench ran 342 episodes, including 18 teacher controls and all six volumes at three densities. At stock density, each of the six seeds settled only 2/12 nominal and 0/6 slick routes. The two nominal successes began within the target radius. The teacher settled 18/18. The 2× reset ring for seed 47 was an exception, settling 4/12 nominal and 5/6 slick, so the first school did not establish reliable timing or density transfer.

### Second school prediction

The first seed often passed near the target at speed and kept turning. Label the states visited by the six trained volumes with the same action-trial teacher. Remove the motor-history field in the second school to test recovery without a direct command echo. This combines two changes, so improved transfer would not isolate their individual effect. Use both the repeated comparison and a new set of angles and delays.

The second school added 72 correction trajectories (34,975 frames). At stock density on 18 fresh scenes across three seeds, recurrent motor volumes held low motion within the target in 54/54 episodes, with no walls. Strict completion was 16/54, including six starts already in range. Reset controls reached 12/54 strictly and held low motion in 51/54. This leaves persistent small motor power as the completion problem.

### Third school prediction

Test a separate learned relief port on the frozen recovery-trained motor volumes. Its three local senses are goal distance, translational speed and yaw rate. Train those quiet senses against exact calibration labels and compose their evidence into a temporal hold. Train the hold on pulses, sustained quiet, and sudden resumption. It should release the drive when quiet is brief or the target moves. Compare the same frozen motor weights with and without this port on a new set of goals, delays and late changes before accepting an improvement.

On the third set of 18 layouts, the frozen recurrent weights improved from 14/54 to 53/54 strict completions with the held-relief port. Late-goal completions improved from 0/12 to 11/12. The matched reset control with relief reached 50/54, so the data do not establish that recurrent memory alone accounts for the benefit. The trial teacher reached 18/18. There were no wall contacts in any of the stock-density arms.

With angular jitter and the same frozen relief and motor weights, the recurrent arm reached 34/54 at half density with one wall contact and 38/54 at double density with no wall contacts. Reset controls reached 46/54 and 52/54. Stock-density transfer clears the pilot bar. Density transfer needs more work and no part is promoted to the shelf here.

Raw compressed traces and weights:

- [First school](../../sphero/results/bolt-motor-school-v1-2026-12-11.json.gz) and [weights](../../sphero/results/bolt-motor-school-v1-weights-2026-12-11.js).
- [Recovery school, repeated and fresh](../../sphero/results/bolt-motor-school-v2-2026-12-11.json.gz) and [weights](../../sphero/results/bolt-motor-school-v2-weights-2026-12-11.js).
- [Paired relief comparison](../../sphero/results/bolt-motor-school-relief-2026-12-11.json.gz) and [density transfer](../../sphero/results/bolt-motor-school-density-2026-12-11.json.gz).

The browser uses the stock-density recurrent seed 11 and keeps the existing controller as its default. The trained volume supplies both raw powers. The physical limits used to label local relief are scaffolding from the simulated task. There is no hardware fit or electrical energy claim.
