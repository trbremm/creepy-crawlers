## 2026-12-11 09:47 — Outer tentacle sections shear under load

Added independent, passive transverse sliders on the outer eight sections of each spatial arm. Each axis uses a 600 N/m spring, 4 N s/m damping, and a nominal +/-12 mm stop. There is no axial translation and no change in muscle commands or capsule shape. This is a joint-level approximation to shear and does not model continuous tissue.

The original soft limits allowed 55.6-57.2 mm radial peaks in the first runs, so tightened just the limit constraints (4 ms reference time and higher impedance), then repeated all three worlds. In an isolated MuJoCo spring test, 3.6 N and -1.8 N gave 6 mm and -3 mm. At +/-30 N, static displacement settled to +/-12.025 mm, then returned to zero when unloaded. In feeding, brief peak per-axis values still reached 19.9-20.2 mm, with 25.1 mm vector magnitude. Average section displacement was about 10 mm in each world.

Ran `node walk/tentacle_toy/multi/capsule_feeding_probe.mjs <11|29|47> shear` on the same starts, prey and kicks as the saved active-twist baseline. Four arms, 16 sections, 24 s per world.

| Mode | Deliveries by seed | Catches | Slips | Self-contact seconds | Between-arm contact seconds |
|---|---:|---:|---:|---:|---:|
| Active twist | 4, 3, 3 | 20 | 3 | 9.18 | 7.10 |
| Active twist + shear | 3, 5, 4 | 26 | 6 | 26.84 | 13.78 |

Shear displaced measurably in all three worlds. Delivery improved in two of three, with more self-contact in every world. This comparison does not establish a general feeding gain. Shear remains optional in the toy and separately switchable from twist.

Final worlds: [11](../../walk/results/tentacle_spatial_20261211T084628458Z_11.json), [29](../../walk/results/tentacle_spatial_20261211T084626944Z_29.json), [47](../../walk/results/tentacle_spatial_20261211T084626748Z_47.json). Initial stop settings: [11](../../walk/results/tentacle_spatial_20261211T084525467Z_11.json), [29](../../walk/results/tentacle_spatial_20261211T084524501Z_29.json), [47](../../walk/results/tentacle_spatial_20261211T084525194Z_47.json).
