## 2026-12-11 09:41 — Shelf twist tracks prey in spatial feeding

Ported the seed-2 fly shelf arrow adder and the two gains from the twist school into the live spatial tentacles. The outer eight sections per arm have opposing axial actuators. On an outer segment in contact with held prey, the new cell drives the section's marked radial face toward the prey centre projected into its own plane. Other twist joints drive toward neutral. The existing reach, depth reflex, suckers and hook still supply their usual commands. The toy has an opt-in switch and radial marks, with the tracked segment marked darker. In open-loop replay the browser module agreed with the school adder to 1e-12 over 150 samples including reset.

Ran `node walk/tentacle_toy/multi/capsule_feeding_probe.mjs <11|29|47> compare-twist`. Four arms, 16 sections, 24 s per world. Matched eight drifting prey at varying depths and kicks per seed. The neutral condition uses the same added axial hinges and actuators as active twist, but holds them toward neutral. The original body has no axial hinges. All three conditions use the buffered depth reflex.

| Mode | Deliveries by seed | Catches | Slips | Mean bearing error | Tracking samples within 15 degrees |
|---|---:|---:|---:|---:|---:|
| Original | 3, 2, 3 | 30 | 8 | — | — |
| Neutral joints | 6, 7, 4 | 26 | 4 | 111 degrees | 95/2201 |
| Active twist | 4, 3, 3 | 20 | 3 | 60 degrees | 417/2258 |

The prediction held for bearing error (lower in 3/3 worlds). Samples are ticks with a held object actually in contact with an outer section. They can differ across controllers. Active tracking delivered fewer than neutral in 3/3 worlds. Neutral and active joints could both roll by several radians under body loads; peak absolute active roll was 5.99 rad and neutral reached 6.68 rad. The new hinge changes the movement of downstream sections and the body's compliance. The sucker still uses the original adhesion geometry and the radial mark does not change its contact area. This trial uses rigid sections; it did not test shear.

Raw matched worlds: [11](../../walk/results/tentacle_spatial_20261211T084103061Z_11.json), [29](../../walk/results/tentacle_spatial_20261211T084104883Z_29.json), [47](../../walk/results/tentacle_spatial_20261211T084103251Z_47.json).
