## 2026-12-09 17:31 — Reversing with place habituation (shelf habit part): results

Follows LOG 2026-12-09 16:57 (tiredness: walls, wedges and wood jams fixed, crevices not). Owner 17:04: "the habituation research will help
with this". Habituation thread (PR 96, plastic links) agreed the "tired of this action" switch is this thread's.

**Code** (`library/reverse.py`): `HabitPlace` runs the shelf part `habit_links_s1` (frozen startle ring + 5-number link rule) live: N=HN
columns (16), ticked at HHZ per second with no input; `fail(th)` = a 3-tick pulse (kind 0) at the column of the bug's compass heading
(obs now carries `th`), response = peak read-out at that column, relative to the first (fresh) response. `TireHabit` = Tire v3 (tired of
pushing without moving, BCOST .5) whose back-up hysteresis is stretched by 1 + HG (1 - h) at each switch to backing up. ARM / CELLS
`tirehabit`. Nothing trained here.

**Trace** (pocket 730001, HHZ 1, HG 6): responses 1.0, .94, .74 at three failed attempts; back-ups 3.4, 4.1, 8.2 s: the stretch works as
meant but builds slowly, because the heading shifts 10-20 degrees between tries (a 16-column ring is 22 degrees a column), so the place
looks partly new. v1 base (food pay-off) with the habit part is worse (crevice 1-3/6 on screens).

**Screen** (S0 730000, 6 per scene; wood W0 330000, 6 days): HG 3, 6, 12, 20, HHZ 1, 2, HN 12, 16: crevice 3-5/6, wedge 6/6, cost 10.2-10.7
(v3 without habit 10.64); wood 8.2-8.3 for all. Picked HG 12, HHZ 1, HN 16 (lowest cost).

**Fresh** (FOLLOW board; S0 950000, 24 per scene; wood W0 320000 + 340000, 36 days):
| arm | crevice | wedge | wall | tight | wood food/min, stuck |
|---|---|---|---|---|---|
| tire v3 + place habituation | 6 | 15 | 4.0 s | 2.0 s | 7.61 ± .82, 9% |
| tire v3 (LOG 16:57) | 2 | 16 | 4.0 s | 2.0 s | 7.64 ± .85, 10% |
| gear_avg_s1_r (toy) | 15 | 15 | 9.9 s | 1.9 s | 6.08 ± .76, 24% |
| hand rule 5 s | 16 | 15 | 7.3 s | 2.0 s | 8.28 ± .77, 9% |

**Reading.** Place habituation triples the crevice escapes of plain tiredness (2 -> 6 of 24) at no cost elsewhere, by stretching back-ups
where the bug failed before, but it builds too slowly for a 30 s scene: the hand rule commits to 5 s from the first block. No swap.
Next: a coarser place code (heading in fewer, wider columns, or position), or the habituation thread's new consequence-schooled rules
(PR 102, habit_world_t30/t300), whose habituated columns make a new place startle 1.1-1.5x (could make the first back-up at a new jam longer).
