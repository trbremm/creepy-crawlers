## 2026-12-11 08:18 — Spatial feeding tentacles run the capacitor and learned contact reflex

Ran the [spatial body protocol](0811-pre-run-mechanically-spatial-tentacle-feeding.md) and [input capacitor refinement](0815-pre-run-leaky-contact-socket-for-the-spatial.md) with `node walk/tentacle_toy/multi/spatial_probe.mjs <11|29|47>`. Three seeds, four arms, 16 sections per arm, 24 simulated seconds each. Each condition got the same eight scheduled drifting objects per seed. The spatial bodies also received matched transverse perturbations. All worlds preserved the simulation clock and finite state. Both self-contact and between-arm contact occurred in every mode. The depth modes had 64 transverse joints per world.

| Mode | Between-arm contact over three worlds | Motor pulses | Measured-travel receipts | Deliveries |
| --- | ---: | ---: | ---: | ---: |
| Planar, both collision switches | 69.86 s | 0 | 0 | 14/24 |
| Spatial, depth servo | 5.50 s | 0 | 0 | 5/24 |
| Spatial, raw schooled reflex | 11.84 s | 834 | 635 | 1/24 |
| Spatial, capacitor and schooled reflex | 8.46 s | 500 | 358 | 6/24 |

The peak absolute tip depth in each capacitor-mode trial ranged from 0.638 to 0.828 m. The refinement reduced pulses in all three seeds (407→143, 225→219, 202→138). The servo had the least total between-arm contact. The capacitor mode is the toy default to expose the new parts. Spatial/planar body, two independent collision switches, and servo/raw/filtered reflex modes are selectable. Reports are measured travel after the local pulse and measured pressure drop. They do not prove that the reflex pulse caused all of the observed motion.

The bridge is hand-built. Existing reach and skin still read the side projection, the transverse actuator uses a depth Jacobian servo, and physical capsules are rigid links with compliant contact. The volume-preserving stretch and shear comparison remains a separate mechanical school. Chromium verified the default 3-D depth and correction display, independent contact controls, all three depth reflex modes, nudge, and planar comparison. Visually checked the current feeding canvas. Shared site hardware and the fetched weights are in the cloud checkout.

Raw matched worlds: [11](../../walk/results/tentacle_spatial_20261211T071453577Z_11.json), [29](../../walk/results/tentacle_spatial_20261211T071530485Z_29.json), [47](../../walk/results/tentacle_spatial_20261211T071530713Z_47.json). Capacitor refinement: [11](../../walk/results/tentacle_spatial_20261211T071614982Z_11.json), [29](../../walk/results/tentacle_spatial_20261211T071615167Z_29.json), [47](../../walk/results/tentacle_spatial_20261211T071615766Z_47.json).
