## 2026-12-12 14:43 — Early disturbances can swell and fade in the hand tree

[Prediction and sequence](1441-prediction-for-a-single-splash-in-the-hand-tree.md) · [Probe](../../ribbon/tree/splash_probe.py) · [Discovery](../../ribbon/tree/results/splash_20261212.json) · [Fresh](../../ribbon/tree/results/splash_fresh_20261212.json)

Run python -B ribbon/tree/splash_probe.py with and without --fresh. Isolated handtree_eig.settle, 128 leaves, 300 random circuits and inputs per batch of three seeds. Continuation matched the original unperturbed code. Flip one node sign at depth 6 once, compare whole-state Euclidean distance to control at each tick. Amplification means >1.05 times initial departure. Recovery means <1% by tick 60. The feedback term includes the parent, sibling and offset.

After 210 ticks none amplified in either batch. Initial all-node correctness at feedback 100/75/0% was 103/300, 300/300, 300/300 and 107/300, 300/300, 300/300 fresh. After one tick instead, at 75% feedback 25/300 then 21/300 amplified and all recovered. Fresh case 218 peaked at 3.415 times its initial difference after 10 more ticks. With feedback off 0/300 fresh amplified. With full feedback 26/300 did, 12 both amplified and recovered, and 13/300 had different signs somewhere at the end. All fresh predictions held.

This tests a fixed graph with the drum coordinate, not a learned hyperbolic point cloud or a criticality measure. Compare the same intervention on identical frozen motifs embedded in curved and flat spaces to isolate geometry.
