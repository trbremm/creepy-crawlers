## 2026-12-09 16:57 — Reversing by tiredness: results (habituation alternates, but crevices need commitment)

Follows LOG 2026-12-09 15:31 (design and predictions). Code `library/reverse.py`: `Tire` (exact control; env TAU, TREC, HYST, PAYV, TK,
TSEE, HAB, BTAU, FR 0-3, FTAU, FMAX, FSTEP, BCOST, BMARG), `TireShelf` (the integrators as decide/integrator.Counter on twoway_s1, PR 92;
TSCALE), ARM=tire|tireshelf, screen CELLS=tire|tireshelf. All FOLLOW board (BEND=leaky), 12 segments, cloud container.
Screens: S0 700000 / 730000, 6 starts per scene, bug A; wood screen W0 330000, 6 days. Fresh: S0 950000 (24 per scene), wood W0 320000
and 340000 (36 days). Result files `library/results/reverse/*tire*`, `screen_leaky_tire_*.json`, `*_leaky_fresh_340000.json`.

**Fresh results, FOLLOW board** (crevice / wedge of 24, wall and tight time; wood food/min ± s.e. over 36 days, stuck share):
| arm | crevice | wedge | wall | tight | wood (36 days) |
|---|---|---|---|---|---|
| forward only | 1 | 0 | 3.7 s | 2.0 s | 6.50 ± .83, 39% |
| hand rule, 5 s straight (yardstick) | **16** | 15 | 7.3 s | 2.0 s | **8.28** ± .77, 9% |
| gear_avg_s1_r (shelf, toy) | 15 | 15 | 9.9 s | 1.9 s | 6.08 ± .76, 24% |
| v1 tired of not seeing food brighter (habituated baseline, frustration by time) | 4 | **17** | 6.6 s | 2.0 s | 4.94, 8% (18 days) |
| v1 on shelf counters | 3 | **21** | 6.2 s | 2.0 s | 6.28, 23% (18 days) |
| v2 frustration counts failed rounds | 7 | 14 | 7.1 s | 2.9 s | 4.61, 5% (18 days) |
| v2 on shelf counters | 10 | 13 | 6.9 s | 2.3 s | 4.17, 3% (18 days) |
| v3 tired of pushing without moving, backing costs (TSEE=99 BCOST=.5) | 2 | 16 | **4.0 s** | 2.0 s | 7.64 ± .85, 10% |
| v3 on shelf counters | 0 | 0 | 6.4 s (21/24) | 2.0 s | 6.67 ± .76, 7% |
Plain tiredness ("v0", pay = food getting brighter, no habituation of the pay-off, no frustration) screened at crevice 0/6.

**Against the predictions.** Crevice + wedge >= the shelf gear (30/48): **no** (best 23, v2 shelf; 21, v1). Walls no slower than forward
+ 2 s: **yes** for v1-v3 (4.0-7.3 s vs 9.9 s for the gear). Wood stuck < 26%: **yes** (3-10%); food >= forward only: only v3 (7.6 vs 6.5,
within the spread). Counter version within 10% of the exact one: **v1 yes** (crevice 3 vs 4, wedge 21 vs 17), **v3 no** (counters
saturate at TSCALE=3 and the bug ends up never switching back in crevice and wedge). The 6-start screens overstated the crevice every time
(4/6 -> 4/24, 5/6 -> 7/24): too few starts for a scene whose outcome flips on small differences.

**What it teaches.**
- Habituation of the action alone makes the bug alternate go-on / back-up in short bouts (2-3 s). That fixes walls, wedges and the wood
  piles' jams, but a crevice needs one long committed back-up: backing out first makes the food look worse, so a pay-off measured on the food
  tires the back-up too soon; a pay-off measured on the body (moving) does not know when it is out.
- The pay-off must habituate too (getting back to the same view is no pay-off), or the bug walks back into the same corner (v0 0/6 -> v1).
- Goal frustration that lengthens the next back-up (FR=3) never built up: the view of the food improves a little in every round.
- On the FOLLOW board the 5 s straight hand rule is the strongest arm in the wood piles (8.3 food/min) and in crevices: committed, long,
  straight back-ups. Neither the trained gear nor tiredness has that commitment.

**Next.** A back-up as one committed unit whose length is set by repeated failure at the same place (place habituation: the ring memory bit /
place map remembers "I was stuck here"), or tiredness on the body level with a commit (hold) part for the switch, e.g. the memory bit set by
the switch and released by the counter. No toy change: nothing beats the shelf gear in the crevice and wedge.
