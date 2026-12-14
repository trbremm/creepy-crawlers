## 2026-12-14 12:16 — Project Einstein prediction for curvature and branching


Project Einstein 01. Before trying spherical focusing, check the old tree screen against the receiver. Hold edge length 1, turn +/-0.7 radians, half reach, radius .8 and exact centered points (no jitter) fixed. Vary inverse curvature radius k from 1 down to 0 by .1, K = -k^2. Scale lengths into and back out of the unit disk model. Count unrelated center pairs within 1.6 as in ribbon/tree/screen.py. Compare radial and phase-free 25 degree sockets, then cut all unintended links. The experiment supplies the geometry, address bits and cone. The frozen gate passes activity to the next fork.

Expect at least one crowded but perfect cone case and flat errors rescued by the cut. Reject if first crowding already spoils every flatter case or isolated links fail. Stop after three mixed reach checkpoints at depth seven, 128 fresh and 512 changed addresses each, fixed off-path labels from placement 4611. Save under einstein/. No training.

Ran python einstein/curvature.py with NumPy 2.5.4 and Torch 2.6.0 CPU, one thread, frozen seeds 1-3. Added a scaled geometry adapter to replay the existing score function. All 11 rows and controls in [Project Einstein](../../einstein/README.md) and [raw scores](../../einstein/results.json). The unit saddle and flat pair counts reproduce 0 and 2191. The unit cone agreed with the cosine rule. Checked all 33 saved rows for completeness and the radial and cut scores against zero and perfect respectively.

At K=-.64 all three models passed 128/128 fresh and 512/512 changed with eight close pairs. At -.49 two stray links coincided with 126 and 504 successes. Unexpected rebound from -.36 to -.25, 473 to 855 close pairs but 66 to 34 stray links and 32 to 78 fresh successes. Flat cone failed every case, cutting competitors rescued all. No changes to the school. Added a roadmap link. Reopen with matched placement noise.
