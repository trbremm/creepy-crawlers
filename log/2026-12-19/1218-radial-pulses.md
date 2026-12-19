# Radial pulse inspection for the twin observatory

Starting point f916612cf. Reused the five displacement taps from the twin
observatory and the existing synthetic Cord recording. Following the L36
reset check, stop each exposure at a relink, missing field or gap above
300 ms. No changes to the controllers, recorded states or hardware.

Decode each signed byte times its own frame peak divided by 127. Use fixed
display scales of 0.52, 0.09, 0.07, 0.006 and 0.006 from the approximate
median peak magnitudes of the simulation. The brightness response is
absolute displacement divided by that magnitude plus the scale, with
violet for negative displacements. The five indicators use peak magnitude.
The additive radial footprint and lingering exposure are visual aids.
They do not measure a physical wave radius. Historical samples have weight
0.31 times exp(-age/0.16) for up to 0.48 seconds and six frames total.
Multiple depths can overlap. Select a slice for depth or Mesh for the old view.

Edge on loopback at 1280 by 720 and LAN at 390 by 844 passed a synthetic
signed pair and small versus large peak check, zero brightness, reconnect
and time gap isolation, five field selections, mesh switch, frozen pixel
equality, slice, quarter speed simulation and live switch. No live motion
test. Refresh the dashboard and tap the indicators below either brain.
