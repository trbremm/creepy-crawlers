# Yin Spark II.1 ? vision, drift, motion and map dreams

Prediction. L219 suggests measuring saturation before interpreting the map.
L80 motivates scoring odometry against hidden twin position. Following
992369c0, retain arrival pressure. Reuse the episodic core, Spark II field,
rolling twin and restart checks. Expect repeated contact to reduce drift.
A tie on noisy returns would limit the result. Compare map rest on future
measurements separately from changing the path.

Development seed 3200 flagged 6/7 applied shoves and ten other moments.
Requiring speed beyond the passive envelope reduced that to 4/7 and zero.
On four pilot paths the first backward reassignment dream worsened mean
future loss from .20913 to .23917 and lost on each path. The default now
pools recent map estimates. Retain the failed arm as a control. The noisy
threshold revision followed inspection of the shoebox recording, so this
recording is development evidence. [Simulation and replay](../../frankenbolt-spark-ii1/README.md)
show a low-noise gain that disappears with strong noise. These experiments
do not establish a general improvement in movement.

Private fixed-input replay, first 6527 frames of the completed Spark II
shoebox run, last 96 held out. Saturation fell from 6447 to 17 readings.
Motion flags fell from 2823 at a fixed threshold to 387 adaptive. There are
no shove labels. The long axis still spanned 1.884 m versus 1.912 m in the
parent. On 407 delayed address returns, adaptive light error .26893 lost
to a trailing 16-sample mean .16844. Future loss .39643 became .38322 after
pooling. The no-anchor arm did better at .33656 after rest. No physical
position reference. Two extra simulated corners from a private checkpoint
(seeds 3437, 3442) escaped in both arms. Stalls rose from 4 and 5 to 5 and
11. Visited cells fell from 38 and 29 to 27 and 26. The parent stays active
in the dashboard. No private checkpoints, body identifiers or traces shipped.
