# Project Einstein · How much room does a message need?

Imagine shining a narrow flashlight down each fork of a tree. A nearby branch can be harmless if it lies outside the beam. In this experiment, flattening a saddle brought more branches together **and briefly made the tree better at delivering messages**.

## Read the bend in the results

Each row uses the same seven forks per path, unit steps and turns of ±0.7 radians. Moving down the table flattens the space. K is Gaussian curvature in inverse squared step lengths. The script uses k = √(−K), scaling every physical length by k in the unit disk and dividing measured distances by k. At zero it switches to ordinary plane geometry.

| K | Close pairs | Stray links | Fresh / 128 | Changed / 512 |
|---:|---:|---:|---:|---:|
| −1.00 | 0 | 0 | 128 | 512 |
| −0.81 | 0 | 0 | 128 | 512 |
| −0.64 | 8 | 0 | 128 | 512 |
| −0.49 | 226 | 2 | 126 | 504 |
| −0.36 | 473 | 66 | 32 | 74–99 |
| −0.25 | 855 | 34 | 78 | 283 |
| −0.16 | 1,330 | 74 | 24–50 | 110–156 |
| −0.09 | 1,641 | 126 | 0–8 | 0–12 |
| −0.04 | 2,001 | 214 | 0 | 0 |
| −0.01 | 2,255 | 358 | 0 | 0 |
| 0 | 2,191 | 344 | 0 | 0 |

Close pairs follow the [old screen](../ribbon/tree/screen.py). Count centers less than 1.6 apart, excluding siblings, parent and child, and grandparent and grandchild. Stray links count unintended receivers inside a 25° half-angle beam and within 0.8 of its emitter. The radius is a soft sigmoid midpoint. More distant receivers inside the beam still get some weight.

At K = −0.36 and −0.25 the counts move in opposite directions. The beam admits fewer nearby competitors even as overall crowding increases. That makes beam overlap worth checking before rejecting a layout. We have yet to isolate which particular links explain the rebound.

## What did the work?

The host supplies a binary address at the forks and aims each emitter halfway along its branch. The [frozen router](../ribbon/tree/router_school.py) propagates activation. A trial requires exactly the requested leaf above 0.5. Fresh starts get eight ticks. Changes get seven ticks from the previous settled state, with four changes per starting address and varied off-path bits. Ranges span three frozen mixed-reach models, seeds 1–3, sharing one centered geometry and label draw per row.

Removing direction gave zero exact deliveries everywhere, even at K = −1 where the old screen saw no crowding. Cutting every unintended connection restored all deliveries everywhere, including flat space. This diagnostic uses known identities. It establishes that interference matters and gives no local rule for removing it.

## Replay

Run `python einstein/curvature.py` from the lab root with NumPy and PyTorch. It prints each model's scores and refreshes [results.json](results.json). The script checks intended distances and compares the unit saddle cone to the three-distance calculation. [Prediction and run log](../log/2026-12-14/1216-project-einstein-prediction-for-curvature-and.md)

This is a fixed spatial simulation with one centered emitter per socket. No training, placement noise, gravity or spacetime dynamics. Before treating any row as a design limit, repeat the reversal with matched physical displacements of the emitters and receivers at both curvatures.
