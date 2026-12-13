## 2026-12-13 12:17 — Biped: mechanics or cognition? Perfect knowledge rescues both lines

<!-- Lookup for this title (python lookup.py <words> for more):
  reflex L12 (you changed biped/oracle_palm.py) For a body, proportions not size make the hard case: the toddler (big head) failed with body-unit gains that held the adult. **Do:** scale gains by each joint's own load and find t
  reflex L37 (you changed biped/oracle_palm.py) Mirrored sides give identical results, so two sides per world only double the count. **Do:** one side per world in schools, and report per side when misses are one-sided. ([seed 2]
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Owner 11:05: "Research: how much of the biped is mechanical problem and how much is cognition problem". [Prediction](1208-prediction-mechanics-or-cognition-in-the-biped.md). Two perfect-knowledge ablations (simulator state handed to the controller), then a ledger of every biped obstacle so far.

**Answer in one paragraph.** Up to 12-12 the biped's big obstacles were mechanical and were solved by designing the body, not by learning: hips that could only swing backward, a robot ankle at the heel, a toddler's spine folding under its head, a foot ringing numerically. Each fix was a large jump (e.g. walk 62% -> 99% up from robot to human proportions). For everything the biped attempts today (stand, shift weight, lift a foot, kneel and lift palms in turn), the body is now capable: **with perfect knowledge it succeeds almost everywhere; what it lacks is knowing**: how fast its weight moves, knowing it in time, re-learning its body as it grows, and noticing drift before acting. One open place where mechanics is untested: the 3-D body has never taken a forward step, even with perfect knowledge, so we cannot yet say what walking in 3-D will ask of the body.

### A. Third palm lift (kneeling toddler): perfect knowledge, used early, rescues it

`python -B biped/oracle_palm.py` (new; MuJoCo 3.3.7, OMP_NUM_THREADS=1). Codex's best clock (`toddler_support_grade.py` at .2, +6 roll, early third stiffness) unchanged; feedback added through its `diagnostic` hook: joint targets move by `-(Kp (c - c_ref) + Kd (v - v_ref))` x the script's own weight-shift direction, c and v the true lateral COM offset and velocity (first attempt's frame), c_ref/v_ref from passing start 6741, |u| <= 1.5, 0.4 s fade-in. Selection: 6741/6743/6747 x mirrors, grid Kp {0,3,10,30} x Kd {0,1,3,10} + two negative-sign controls, onsets 5.6/6.5/8.0 s ([palm_dev_grid2.jsonl](../../biped/results/oracle/palm_dev_grid2.jsonl)).

- Baseline reproduced: 4/6 (6743 fails, both mirrors), as in SUPPORT_DIRECTOR.
- **Onset 8.0 s (the third attempt itself): no gain rescues 6743** (all 16 settings 4/6 or worse; Kp 100 drops 6747). Feedback that starts at the lift is too late: 6743's COM is already 21 mm further out and drifting at 22 mm/s at 8.0 s (6741: 3 mm, 8 mm/s).
- **Onset 6.5 s (during the second hold): Kp 30 passes 6/6 at every Kd (0, 1, 3, 10)**, a plateau, mean |u| .06 of the scripted shift. Onset 5.6: one isolated 6/6 (Kp 10, Kd 0), the rest 4/6. Negative sign: 1-2/6 (the sign matters).
- Frozen (onset 6.5, Kp 30, Kd 3), tested ([palm_test_k30_d3_on6.5.jsonl](../../biped/results/oracle/palm_test_k30_d3_on6.5.jsonl)); mirrors identical, so independent starts:

| Starts | Clock alone | Clock + oracle feedback | Mean |u| |
|---|---:|---:|---:|
| Held-out 6811, 6813, 6817 | 2/3 | **3/3** | .04 |
| Fresh 6901-6920 | 6/20 | **19/20** | .15 |

No start that passed with the clock failed with the oracle. The one fresh failure (6910) breaks at 6.95 s, during the second attempt, with or without feedback. Strict (no momentary knee unloading) is 0 in both arms, as before.

Against the prediction (>= 10/12, >= 80% fresh): held. Surprise: the fixed clock is much worse on fresh starts (6/20) than on the six development starts (4/6 starts) it was chosen on.

### B. Upright toddler shift-lift-recover: perfect knowledge 144/144, no velocity 0/144

`python -B biped/oracle_stand.py` (new). Frozen ideal-sense toddler gains growth_toddler_s1-3, g 0/.5/1, starts 900000-900007 x 2 sides, kick x3 ([stand.json](../../biped/results/oracle/stand.json)). Recovered of 16 (gains s1 / s2 / s3):

| Knowledge | Toddler g 0 | g .5 | Adult g 1 | Total |
|---|---|---|---|---:|
| Ideal (true COM place and velocity) | 16/16/16 | 16/16/16 | 16/16/16 | **144/144** |
| 20 ms late | 14/16/16 | 14/16/16 | 16/16/16 | 140 |
| 60 ms late | **0/0/0** | 6/14/2 | 16/16/0 | 54 |
| Place only, velocity unknown | 0/0/0 | 0/0/0 | 0/0/0 | **0** |
| Blind (plan from perfect first-tick knowledge, no feedback) | 0/0/0 | 0/0/0 | 0/0/0 | **0** |

Blind still unloads the swing foot (106/144) but never lifts. Unknown velocity never lifts either. Prediction (ideal 48/48 per size, novel < 50%, blind ~0): held, novel worse than predicted. Caveat: these gains were schooled WITH velocity, and co-adapt to their senses: the converse also holds (growth_live rows: gains schooled on the toddler's own senses get 0-9/16 with ideal velocity at most sizes). So "0 without velocity" says these controllers cannot do without it, not that no controller could. The 12-13 02:45 run did balance the toddler on a pressure-derived velocity (16/16 s1, 11/16 s2, s3 no) after re-schooling.

**Freshness depends on size**: 60 ms stale knowledge kills the toddler (0/48) and spares most of the adult (32/48). The toddler's body time T is shorter, so the same delay is a larger fraction of it. A mechanical fact (size) sets a cognitive requirement (how fresh knowledge must be).

### The ledger (each obstacle, its fix, and which side it was on)

Mechanics (body, actuators, contact, numerics), all found 12-01 to 12-12, all with a design fix:
1. 12-01 planar biped failed; Walker2d hips could only swing backward (range -150..0). Fix: hip range -45..120 (12-09). Body.
2. Robot ankle at the heel: backward shoves always fell. Human proportions (heel behind ankle): all shoves held, layered walk 99% vs 62% up (PR 107). Body: the largest single gain in the line.
3. 4 ms brain tick + port lag fell; 2 ms works (12-09). Timing of control against body dynamics (same family as B's 60 ms result).
4. Slopes > 7 degrees saturate the hips (effort, 12-09). Actuator strength, open.
5. 3-D body: neutral PD stands 0/16 at every size; the toddler's spine and neck fold. Fix: stiffness = 5 x each joint's own gravity load (L12): 10/16 toddler, 16/16 adult (12-12 20:48). Actuation rule.
6. Light toddler foot rings at 2 ms: damping cap (simulation numerics).
7. Palm collider centre overstates slip by 3-4x (L51). Measurement.

Cognition (sense, know, learn, decide):
8. Where the weight is: learned from sole pressure, toddler 48/48 (12-13 01:26). Solved.
9. How fast the weight moves: not felt (L32); B shows it is required for these controllers (0/144 without). Open, the central gap.
10. Knowing in time: 20 ms is fine, 60 ms kills the toddler (B). New.
11. A body sense learned small does not fit the grown body (adult 0/16); re-learning at each size fixes it (15/8/16). Body schema must grow with the body.
12. Practice: one-sided sense bias from practice ending at falls, learning while tipping (L23, PR 283); doubting the soles only helps through surprise (L70).
13. Controller and sense co-adapt: own-sense gains fail with the true velocity (growth_live rows). The 'mind' is the pair, not either part.
14. Third palm lift: looked like a movement/contact problem after 15 fixed schedules and a per-start chooser (L50: 8/12 max). A shows it is knowledge: the body can do it from 19/20 fresh starts if it knows its lateral drift during the hold.
15. First spatial lift stalled at weight transfer (12-12 06:27; ankle roll only, no COM knowledge). The support scaffold with COM feedback shifts and lifts 16/16 at all sizes: also knowledge, in hindsight.
16. Sudden stop from walking: exact adders stop no better than shelf ones (0.27 vs 0.24 m/s left) -> the board's plan, not its parts (12-11 21:31). Decision, open.

Substrate (the volume parts computing, neither body nor mind): adders fed below their schooled range (PIN=2 on the planar board; toddler support scale .5 -> 2: s3 79 -> 186/192, L35), clocks (hold cell fades, relay chain works), field adders at 1/2x. Fixed by reading the part's datasheet.

**Split.** By count, 7 mechanical, 9 cognitive, 3 substrate. By where the line stands now: mechanics is solved for every movement attempted so far, and each remaining failure traced in A and B is a failure to know. Rough weight: earlier, mostly mechanics; now, mostly cognition, with one unmeasured block (3-D stepping).

**What it implies.** (a) Before schooling any new skill, first run it with perfect knowledge (an oracle controller). That separates the mechanical bar from the cognitive one in an afternoon; the palm line spent a day of clocks on a question one oracle run answers. (b) The two lines should stop tuning schedules and gains and ask what the creature can feel: the palm toddler needs its lateral drift during the hold (can sole and knee pressure carry it, as they carry the upright toddler's weight place?); the upright toddler needs velocity, fresh within ~20 ms at toddler size. (c) For walking in 3-D, build the oracle step first.

Not done: the oracle in A uses one channel and one reference start; c and v come from the simulator; no learning anywhere; mirrors double counts only. Next: replace A's oracle c by a felt estimate (sole/knee/palm pressure centre) on the same starts; an oracle forward step for the spatial human.

Also kept: [palm_dev_grid.jsonl](../../biped/results/oracle/palm_dev_grid.jsonl), the first screen (feedback switched on abruptly at 8.0 s, Kp 0-100, Kd 0-30): 4/6 at best, Kp 100 2/6; the switch-on step cost support within 4-18 ms at high gains. It led to the fade-in and the earlier onsets above.
