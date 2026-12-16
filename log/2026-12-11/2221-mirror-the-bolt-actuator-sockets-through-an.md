## 2026-12-11 22:21 — Mirror the BOLT actuator sockets through an oriented connection


Prediction: connect two identical local actuator traces to a two-rail yaw port. Straight and crossed endpoint order should yield exact opposite fields for equal pulses, and swapped commands and reflected gyro should exchange acquired coefficients. The same-orientation control should reinforce instead of cancelling. Preserve each archived BOLT race, plus the same-direction carriage. This tests orientation of socket wiring in a scalar reference.

Results: node sphero/check-motor-seam.mjs passed cancellation, same-direction reinforcement, double-crossing restoration and 1,200 mirrored live-body ticks over three seeds. Exchanging the defect and commands exchanged acquired gains and reversed physical yaw within 1e-12. All 18 BOLT archive rows remained identical, and all six parallel-drive carriage fixtures passed. Reuse the oriented scalar port. A sampled spatial seam remains a separate experiment. Method documented in SCHOOLS.md and AGENTS.md.
