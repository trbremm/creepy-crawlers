## 2026-12-09 10:01 — Place memory rung 2: a map of ring bits in the critters library bug, read back through the eye (design, predictions)


Stands on the shelved ring bit (`bit_ring_b4_s2`, log 2026-12-09 bit school round 4) and on the critters toy's library bug with the eye
ring + danger eye (`d1`, PR 67). Nothing trained.
- **Map** (`walk/web/libbug.js` MemMap): one ring bit (n 3, mirror pair) per 4 m cell, made on first write. A cell is stepped until it
  has been quiet 60 ticks (then it is a fixed point to 1e-7: checked in Python, |Δh| 3e-8 from tick 80). JS ring bit vs Python:
  `node walk/web/mem_test.js` 4.2e-7 worst over 420 ticks.
- **Writes (hand rules, labelled):** eating a moth or berry writes + (3 ticks) into the food's cell; arriving in a + cell (head inside it)
  with no ripe food within 3.5 m writes − (found empty).
- **Read (no new part):** every + cell 4–30 m away shines as dim food, 0.6 × (1 − d / 30 m) × bit / 0.8, into the same 12-eye ring
  (element-wise max with real food, which fades over 15 m). Position = the bug's true head position (the hand map uses dead reckoning; not
  here, a known simplification).
- Page: Memory buttons off / map in the library bug row; + cells drawn as ash rings with three knots, written-off cells as faint ember rings.
- **Test** `node walk/web/mem_toy_eval.js ARM W0 NW SECS SPIDER` (copy of danger_toy_eval.js): arms off / map, the same 48 island
  worlds (seeds 1–48), 120 s, spider off and on; food eaten by the watched library bug (A, eyes d1), deaths.
- **Prediction:** map eats 10–25% more with the spider off (berries regrow in 25 s at fixed bushes, the eye sees 15 m, the island is 62 m
  in radius); moth memories are wrong (moths respawn elsewhere) and get written off on arrival; more pit deaths are possible (remembered
  food near a pit pulls it back), within ±2.
