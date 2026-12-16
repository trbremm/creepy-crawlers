## 2026-12-11 20:56 — Prediction for sensory volumes carried by shearing capsules

Place three capsules on transverse hinges and use the existing
volume-preserving MuJoCo collision proxy. Prescribe zero and two
nonzero strains, then give every sensing rule the same contact
points and forces. Use the same regular surface patch layout,
pickup radius, capacitor and frozen reflex. Compare rigid patches
attached to each hinge, patches and normals carried by shear
with fixed tissue neighbours, and carried patches with neighbours
selected by current spatial distance.

Run a sliding sphere, adjacent same-side taps, opposite-side taps,
and two independent taps on sections brought close by folding.
Use both sides and two contact strengths. Compare pickup over
physical contact ticks, patch-normal bearing error, first reflex
command on each contacted section, and charge handoffs. Label
handoffs with different physical obstacle IDs as false. The
controller does not receive those IDs when deciding to transfer.

Predict rigid and carried patches match at zero shear. Carried
patches should improve pickup and direction under strain. Fixed
tissue neighbours should support the slide while avoiding direct
transfer between nonadjacent sections on the folded fixture.
The physical replay keeps reflex commands outside MuJoCo, so
these are sensory measurements on matched collisions.
Follow-up after the first screen: carry positions while keeping the
resting normals. This isolates pickup from direction transport. Use
the same tissue neighbours. Predict pickup matches fully transported
patches and bearing error increases under shear.
