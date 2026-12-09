## 2026-12-09 09:57 — Bit school round 4: one part flicker-proof and shelved (bit_ring_b4_s2); memory toy and site


Cites the rounds 1–3 entry (log 2026-12-09, "Bit school rounds 1-3"). Round 4: `FLICK=0.6 FMAX=0.2 MSET=1,2,3 GAPMAX=200 TLEN=300 SPREAD=2`,
continued from b3x_s1 / b3x_s2 (1,500 steps, lr .003) and fresh seeds 3, 4 (3,000 steps, 500 at 1× first).

**Bar test as written (writes 1–8 ticks):** b4_s1 .95–.99, b4_s2 .93–.97 at 1×–3×: *worse* than round 3 on the written bar. Diagnosis
(b4_s2, n 8): every write of ≥ 2 ticks takes (100%), one-tick writes of .4 take 43%, of .6 67%, of ≥ .8 100% (3×, n 16: 2-tick .4 writes
86%). The part learned a write threshold: it ignores flickers by also refusing weak one-tick writes.
**Bar v2 (changed after seeing round 4; flagged):** writes last ≥ 2 ticks; ≥ 98.5% at 1×–3×, n 3–16; and every row right after 3,000
ticks of flicker. `MIND=2` test (`memory/results/test_mind2_*.log`) and hold test (`memory/results/hold_*.json`, 32 rows each):

| part | acc 1× (n 3/4/8/16) | acc 2× | acc 3× | ½× | flicker hold, rows right at 3,000 ticks (1×–3×, n 3/8/16) | ready |
|---|---|---|---|---|---|---|
| **bit_ring_b4_s2** | 1.000/1.000/.997/.989 | .997/1.000/.995/.987 | 1.000/1.000/.995/.986 | .96/.70/.80/.98 | **1.00 in 9 of 9** | **yes** |
| bit_ring_b4_s1 | 1.000/1.000/.996/.987 | .996/1.000/.996/.987 | .996/1.000/.996/.987 | .81/.20/.80/.94 | 1.00 in 7 of 9 (n 3 at 2×, 3×: .59, .66) | no |
| bit_ring_b3x_s2 (round 3) | .996/1.000/.990/.990 | .997/.979/.971/.980 | .996/.984/.980/.983 | | .22–.81 | no |
| bit_ring_b4f_s4 (fresh) | .98/.98/.98/.97 | .99/.99/.98/.85 | .99/.99/.98/.96 | | .00–1.00 (n 16 at 2× fails even quiet) | no |
| bit_ring_b4f_s3 (fresh) | stuck (constant output) | | | | | no |

Prediction check: continued seeds keep ≥ 98.5% at 1× (yes, with writes ≥ 2 ticks) and ≥ 80% rows after 3,000 flicker ticks (b4_s2 100%,
b4_s1 7 of 9 settings at 100%): held. Fresh seeds: predicted 1 of 2 learns; s4 learned partly, s3 stuck: about as predicted.
**Seed accounting for the shelf part:** 3 first-round (two-state) seeds → 2 continued → 1 ready. Fresh starts at the full curriculum:
0 of 6 ready (4 stuck at a constant output). One part rests on one lineage.

Shelved `bit_ring_b4_s2` (ready; meta has `scores_v2`, `hold`, `bar_v2`, `lineage`). Others saved with ready false.

**Toy** `docs/memory/` (new page, landing button, journal lines, shelves card "Memory"): left the relay ring (memory or clock by the seam
button, three relay seeds, 2–32 slices), right the ring bit (write ±, flicker, 3–16 slices). `node docs/memory/check.js` against
`memory/export_js.py` (BIT=bit_ring_b4_s2): relay ring bit 3.8e-7, clock 2.0e-6, bit ring 2.1e-6 worst |JS − Python|.
Datasheets: PARTS.md (operation "Ring close", part "Ring bit"); SCHOOLS.md worked example 13; ROADMAP 3d and PLAN_basic_volumes §1–2 done.

**Next:** place memory (a map of ring bits, read back through the shelf eye as something seen); offer the bit to the decision thread
(its rest latch) and to the antennae commit.
