## 2026-12-11 09:50 — Capsule shear preserves volume under two-axis load

Ran `node walk/tentacle_toy/multi/capsule_shear_probe.mjs`, testing a capsule with 30 mm radius and 100 mm cylindrical length under X, Y, and combined platen loads. The capsule deforms via (x,y,z) -> (x+sx*z,y+sy*z,z), with determinant one. At equilibrium the energy is the sum of an affine shear spring (G times volume in each strain coordinate) and the platen contact springs. For positive-side pressure on the distal cap, its support in the loading direction is radius plus strain times length. The test checks balance on both axes at every sample.

An 8 mm platen indentation produced 6.21 mm of distal displacement and 3.93 N of reaction in either axis. At simultaneous 8 mm and 5 mm indentation, the predicted displacements were 6.21 mm and 3.88 mm. Displacement returned to zero on release. Across 123 load and release samples, the maximum relative signed mesh-volume drift was 4.44e-16. The determinant is the exact volume guarantee; the mesh is a numerical check.

The bench draws the deformed material section and computes its volume from the same mesh the probe checks. The feeding toy uses rigid capsules and its older passive slides are labelled joint compliance. This experiment establishes a capsule material law and a quasi-static contact fixture. It does not integrate deforming contacts and adhesion into the feeding physics.

[Results](../../walk/results/tentacle_capsule_shear_20261211T084907088Z.json) · [Bench](../../docs/tentacle/capsule-shear.html)
