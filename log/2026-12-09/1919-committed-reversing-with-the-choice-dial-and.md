## 2026-12-09 19:19 — Committed reversing with the choice dial and the effort cell: results

Coordinator pass 12-09 18:51 (owner: "a pass to update some threads next jobs after recent updates"): crevices need commitment; the choice
dial (decide/dial.py, PR 98) commits, and the effort cell (PRs 99/104) gives "pushing without moving". Follows LOG 2026-12-09 17:31.

**Code** (`library/reverse.py` `DialGear`, ARM / CELLS `dial`; nothing trained here): the gear is the head of a choice dial (twoway_s2 ring,
12 slices; go on at 0 deg, back up at 180). The head turns one way only, like a clock hand: the shelf effort cell (effort_lp94_s1, field
low-pass of u = clip(ECE (1 - forward speed), +-.5)) winds it while it reads above ETH (PR per tick of excess, a tick at half a tick pending);
while backing, every DBACK/6 m travelled backwards turns it one slice, so a back-up is a committed distance (DBACK m); walking freely
unwinds a half-wound hand. Back-ups straight (TK 0). Optional place habituation (HABP=1, HabitPlace as in 17:31) stretches DBACK.

**Screen** (S0 730000, 6 per scene, bug A; wood W0 330000, 6 days; cost = mean time to food): DBACK 2.5 / 4 / 6: cost 12.3 / 9.8 / **7.2**
(gear 9.4, hand -), crevice 4 / 6 / 6 of 6, wood 6.2 / 8.8 / 3.8; ETH .4, PR .3 and place habituation (HG 3, 8) no better.

**Fresh** (FOLLOW board; S0 950000, 8 scenes x bugs A-C; plus S0 960000, 16 more crevices and wedges, bug A; wood W0 320000 + 340000, 36 days):
| arm | crevice 24 + 16 | wedge 24 + 16 | wall | tight | wood food/min, stuck |
|---|---|---|---|---|---|
| dial, 4 m | 6 | 9 | 3.6 s | 2.0 s | 7.50 ± .82, 9% |
| dial, 4 m + place habituation | 10 | 11 | 3.6 s | 2.0 s | 7.61 ± .83, 10% |
| **dial, 6 m** | 9 + 7 = **16/40** | 13 + 11 = **24/40** | **3.8 s** | 2.0 s | **7.94** ± .73, 6% |
| gear_avg_s1_r (toy) | 15 + 12 = 27/40 | 15 + 11 = 26/40 | 9.9 s | 1.9 s | 6.08 ± .76, 24% |
| hand rule 5 s | 16 + 13 = 29/40 | 15 + 12 = 27/40 | 7.3 s | 2.0 s | 8.28 ± .77, 9% |
| forward only | 1 + 0 | 0 + 0 | 3.7 s | 2.0 s | 6.50 ± .83, 39% |

**Reading.** The committed back-up made from shelf parts is the best of today's abstract arms: walls as fast as forward only, the wood piles
about as the hand rule (7.9 vs 8.3, within the spread) and better than the trained gear (6.1), and crevices 16/40 (tiredness 2-6/24).
Still short of the gear and the hand rule in crevices (27, 29 of 40). The screen overstated crevices again (6/6): the fresh set has 8
distinct scenes only and every arm fails the same 3 of them, so 16 more were added. The hand rule also backs up when its steer has been
saturated for 2.5 s (a turn the body cannot make); the dial only hears effort (speed shortfall), so in crevices where the bug circles
instead of pushing it never winds. No toy swap (crevices).
**Next:** a second winding input from the steer ("turning without turning": steer saturated, heading not changing), as a field low-pass
like the effort cell; then the same fresh sets.
