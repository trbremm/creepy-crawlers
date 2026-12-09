## 2026-12-09 00:54 — Turning by bending: fresh tests, reverse walking, the bend cord schools failed


Follows LOG 2026-12-09 00:13 (design and predictions). Owner, 00:14: "They should be able to do that in reverse too."

**Board as tested (ARM=joint, `library/bendsteer.py`).** The first board (one long relay chain clocked by distance) was dropped: the
shelf relays drift over 60-120 slices (see 00:13). Now **each joint has its own relay piece** (`[F P P P P]`, part `relay_avg_s2`), whose
field slice hears the bend sensor of the neighbour on the leading side; all pieces tick once per SEG/5 of travel (odometer from the
forward-speed sense; measured piece lag 5 ticks = one segment). The steer bends the leading joint (-steer x 0.5 rad). Legs hear no steer.
Part chosen on a screen with bug A, 12 segments (turn + slalom, both directions): relay_avg_s2 best of the averaged relays (side 0.14-0.15,
tail off path 0.58-0.69 m; relay_avg_s3 0.17-0.20 / 0.67-0.97, it overshoots and coils the body).

**Reverse (no training).** `compose.Brain` spec `reverse`: each leg mirrored front to back (own swing in and swing out negated; the steer
the legs hear mirrored too). The same trained legs then walk tail first at the same speed (12 segments, 10 s: x -19.9 / -20.0 / -19.1 m
vs +20.0 / +20.1 / +19.1 forward, bugs A/B/C). The odometer runs backwards, so the pieces hear the tail-side neighbour and the steer bends
the last joint; the eyes sit at the tail (`lead_pose`).

**Fresh tests** (`library/results/bendsteer_*_fresh.json`, summary `library/results/bendsteer_summary.md`): bugs A, B, C (the toy mixes;
B and C never used for choosing), 6 / 12 / 16 segments; turn (steer 0.5 held 8 s) and slalom (+-0.5 switched every 3 s), one start per bug
and sign; bug.py arena 6 worlds per bug and direction (18 days per cell).

| segments | turning | food/min head first | tail first | sideways turn / slalom | tail off head's path, slalom |
|---|---|---|---|---|---|
| 6 | legs (before) | 12.0 | 12.0 | 0.286 / 0.262 | 0.78 m |
| 6 | hand rule | 13.6 | 10.8 | 0.115 / 0.101 | 0.15 |
| 6 | bend board | 12.8 | 11.7 | 0.128 / 0.130 | 0.16 |
| 12 | legs (before) | 4.7 | 2.0 | 0.218 / 0.195 | 2.04 |
| 12 | hand rule | 17.2 | 15.0 | 0.120 / 0.096 | 0.67 |
| 12 | bend board | **14.0** | **14.2** | 0.141 / 0.152 | 0.61 |
| 12 | bend board + legs steer too | 13.4 | 10.4 | 0.124 / 0.183 | 1.86 |
| 16 | legs (before) | 1.8 | 0.4 | 0.183 / 0.164 | 3.68 |
| 16 | hand rule | 18.3 | 16.8 | 0.121 / 0.094 | 1.51 |
| 16 | bend board | **13.7** | **12.7** | 0.136 / 0.158 | 1.40 |
| 12 | bend board, pieces at ½× / 2× / 3× density | 15.8 / 15.3 / 13.8 | 16.4 / 13.4 / 14.3 | 0.15 / 0.13 / 0.11 (slalom) | 0.66 / 0.61 / 0.65 |

Turn radius at steer 0.5: legs 3.8 / 9.5 / 15.0 m at 6 / 12 / 16 segments (a long stiff body barely turns); bend board 4.1 / 2.8 / 2.7.

**Against the predictions.** (1) bend cord school reaches the bar from 2-3 of 3 starts: **wrong**, 0 of 4 (below). (2) the board matches the
hand rule within 10% radius and 0.02 sideways: **partly**; radius 15% tighter (2.8 vs 3.3 m), sideways 0.02 worse turning but 0.05 worse in
the slalom; it beats legs and the arc control on the slalom (arc 0.24 sideways, 1.3 m off path, bug A probe). (3) bending eats at least as
much as legs at 12-16 segments: **yes**, 3x at 12 and 7x at 16; at 6 segments about equal (12.8 vs 12.0). Tail first, the legs bug almost
starves at 12-16 segments (2.0 / 0.4) and the bending bug eats 14.2 / 12.7.

**Failed: two bend cord schools** (`library/bendcord_school.py`, parts `bendcord_avg_f*_s*`, not ready). Fine-tune averaged relays
(relay_avg_s1-3 as starts; averaged links; density ½×-3×). v1: long chains (24-60 slices) holding values 20-200 ticks, 500 steps x 4 starts:
the hold test did not improve (12 joints mean error 0.11-0.15, 24 joints 0.30-0.35). v2: one piece (4 or 8 slices), steady ticks weighted,
1,500 steps x 4 starts: piece error 0.038-0.062 at 1x (bar 0.015; the old summed relay_s1 has 0.013, relay_avg_s2 0.033), and in the body
all four did worse than relay_avg_s2 (screen above). The averaged rule seems to cost precision here, as for the other cells (PARTS.md).

**Toy.** New page `docs/bend/` (tank vs bend side by side, same parts and world, head or tail first, 4-16 segments, drawn with
`docs/style/pyro.js`). Critters toy: Library bug gets Turn (bend / legs) and Walk (fwd / back) buttons, bend on by default.
JS check `node walk/web/bend_test.js` against `python library/bendsteer.py --ref` (A 12 seg forward, B 8 backward, C 16 forward):
brain alone within 1.1e-4 (legs) and 1.2e-5 (bends); closed loop same food in 3/3, but positions part after 209-267 ticks (the odometer
threshold turns 1e-5 differences into a relay tick one step apart; the body alone matches to 6e-14).

**Odd / open.** The hand rule (a leaky follower of the real neighbour bend) still beats the board by 3-5 food at 12-16 segments and on
slalom sideways; the piece's ~0.03 copy error adds up along the body. Ideas: a piece read as a leaky follower (the field hears the gap
between neighbour and own bend), or a twist join comparing angles exactly. The seeing bug and the arena still turn with the legs.
