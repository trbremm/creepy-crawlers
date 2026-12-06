# Water: buoyancy and drag. Predictions written before running (2026-12-05 17:45)

Setup, 2-D:
- Hand-written brain, redesigned muscles, solid arm, straighten 0.03.
- Mixed objects (small / ball / big / rod / box), drifting at 0.3 m/s.
- 20 games of 60 s, seeds 101–120, on 8 and 16 segments.

How the water works:
- MuJoCo's fluid option gives water drag (density 1000, viscosity 0.0009). In a check, it gave no buoyancy.
- So buoyancy is gravity compensation = water density / object density:
  - small 600 kg/m³ (rises);
  - ball 1000 (hovers);
  - big 1300 (sinks);
  - rod 800 (rises);
  - box 1500 (sinks).
- The arm has the density of water, so it is neutral.
- The brain's gravity cancelling now subtracts the buoyancy MuJoCo already applies.
- Drifting objects keep their sideways speed but are free to rise and sink.

Predictions:
1. Water eats more than air on both lengths: the arm is lighter. At least +10%.
2. Water knocks fewer objects away than air on both lengths: drag slows fast swings.
3. In water, the sinkers (big, box) are eaten less often than in air, while the floaters and the hoverer hold up.

## Results (18:00), 20 games × 60 s, side view, hand-written brain

| | 8 segments: eaten / knocked away | 16 segments: eaten / knocked away |
|---|---|---|
| air | 255 / 90 | 207 / 84 |
| water, strong buoyancy (600–1500 kg/m³) | 56 / 8 | 82 / 2 |
| water, strong buoyancy, no drag | 98 / 12 | 88 / 10 |
| **water, mild buoyancy (920–1120 kg/m³; the toy's setting)** | 156 / 57 | 162 / 49 |

- Strong buoyancy: no big balls or boxes eaten at all.
- Mild buoyancy, sinkers eaten / drifted by: big 4 / 62, box 3 / 55 (8 segments).
- 3-D, mild buoyancy, 8 segments: 92 eaten vs 164 in air.

Predictions:
1. **Failed, the other way:** water eats less (−39% and −22% with mild buoyancy).
2. **Held:** fewer knocked away in every water setting.
3. **Held for the sinkers** (big and box nearly never eaten in water). The floaters hold up: rods 35 / 55 in water vs 38 / 69 in air on 8 segments.

Reading:
- Moving through the water is not what costs: without drag it is still much worse.
- Objects leave the reach band vertically before the arm gets there. Sinkers drop below the tip's reach (the floor is at 0.4 m, the tip reaches about 0.6 m). Floaters rise against the roof close to the base, where the arm must curl back.
- A brain that goes for the sinkers first would help.

Bug fixed on the way: parked objects off-stage had buoyancy too. Floaters rose and sinkers lay on an endless floor plane (15 contacts every step); a long run hit the 2 GB WASM limit. Parked objects now get neutral buoyancy.
