# Lab log (Claude in VS Code)

Current day only. Earlier days are in `log/` (one file per day the entries were added; `python log/rotate.py` moves finished days):

- [2026-11-30](log/2026-11-30.md): 1 entry (2026-11-30)
- [2026-12-01](log/2026-12-01.md): 28 entries (2026-12-01)
- [2026-12-02](log/2026-12-02.md): 37 entries (2026-12-02)
- [2026-12-03](log/2026-12-03.md): 26 entries (2026-12-03)
- [2026-12-04](log/2026-12-04.md): 45 entries (2026-12-01 ×4, 2026-12-02 ×7, 2026-12-03 ×7, 2026-12-04 ×27)
- [2026-12-05](log/2026-12-05.md): 101 entries (2026-12-04 ×36, 2026-12-05 ×65)
- [2026-12-06](log/2026-12-06.md): 87 entries (2026-12-06)
- [2026-12-07](log/2026-12-07.md): 83 entries (2026-12-06 ×9, 2026-12-07 ×74)



## 2026-12-08 05:12 — Mirror-paired twist tree, arm D with six more seeds: design and predictions (before running)

**Owner** (choosing option 1 of the 2026-12-07 21:57 entry): six more seeds of arm D, to see how often the good motif (seed 2) appears.

**Run.** `PAIR=1 PHASE=1 UNIQ=1 DIR=0.25 GEO=hyp SEED=<4..9> python ribbon/tree/twisttree.py`, 6 in parallel, 4,000 steps, same test trees as before. No code change.

**What 2026-12-07 21:57 suggests:**
- the seed picks the motif;
- the good seed was already at .94 / 1.00 of training trees all right at steps 1,000 / 2,000, against .58–.59 / .58–.78 for the weak ones;
- weak seeds fail plain OR in a fixed way (every "off" with ≥ 4 leaves below is called "on").

**Predictions:**
- **Q1.** Of seeds 4–9, between 1 and 3 reach ≥ .95 every node right at depth 3. Over all 9 seeds of D, that gives a rate of about 1 in 3. 0 of 6 would mean seed 2 was lucky; 5 or 6 of 6 would mean seeds 1 and 3 were unlucky.
- **Q2 (a screen for parts).** The training score at step 2,000 sorts the seeds: every seed that passes Q1 is at ≥ .9 there, and every seed below .9 there fails Q1.
- **Q3.** Every seed that fails Q1 fails plain OR with the same "off above height 1" pattern, depth-3 plain all ≤ .90.

## 2026-12-08 05:34 — Plan for the next basic volumes saved (`ribbon/PLAN_basic_volumes.md`); owner: Game of Life is not a target any more

- **Owner:** Game of Life "doesn't match the strong suit of this method" (told to the composition thread). Its lessons are kept and carried to shape-matched parts: latching, cross-talk at joins, and that a part must follow its current input (the composition thread's `track` training is the same cure as the twist tree's worst-start term).
- **Owner asked which basic volumes come next.** Saved as a plan, nothing started:
  1. **One ring, two jobs.** With an even number of seams it is a memory bit with write control; with an odd number, a clock (ring oscillator). Adding a seam turns a memory into a clock.
  2. **The curved tree run downward:** a decoder / router.
  3. **A flat torus:** position memory and path integration.
  4. **A delay line:** low priority; travel round the loop was already tested in `loopmem.py`.

  Order 1 → 2 → 3, under the bar "exact at the trained size in every seed".

## 2026-12-08 05:45 — Arm D with nine seeds: 5 of 9 reach the bar at 8 inputs; the failures are one family that a step-1,000 screen separates; still not exact in every seed

**Run.** As 05:12: `PAIR=1 PHASE=1 UNIQ=1 DIR=0.25 GEO=hyp SEED=<4..9> python ribbon/tree/twisttree.py`, 6 in parallel, about 30 minutes. Results `ribbon/tree/results/twist_hyp_a0.7_s<s>_phase1_dir0.25_uniq1_pair.json`, logs `ribbon/tree/logs/twist_hyp_<s>_phase1_dir_uniq_pair.txt`. Same test trees as every earlier arm (200 per depth).

**All nine seeds of D** (every node right, depths 3 / 4 / 5 / 6 / 7; worst start at depth 3; plain OR trees at depths 3 / 7; training trees all right at steps 1,000 / 2,000):

| seed | twisted | worst start, d3 | plain d3 / d7 | training at 1k / 2k |
|---|---|---|---|---|
| 1 | .735 .465 .185 .005 0 | .72 | .880 / .170 | .59 / .58 |
| 2 | **.995 .97 .86 .755 .535** | .99 | 1.00 / 1.00 | .94 / 1.00 |
| 3 | .815 .52 .245 .03 0 | .815 | .880 / .170 | .58 / .78 |
| 4 | .79 .68 .29 .05 0 | .82 | .880 / .170 | .53 / .58 |
| 5 | **.99** .85 .685 .465 .205 | .995 | 1.00 / .94 | .86 / .92 |
| 6 | **.99** .87 .665 .44 .18 | .995 | 1.00 / .94 | .91 / .94 |
| 7 | **.975** .83 .55 .37 .07 | .965 | 1.00 / .94 | .81 / .86 |
| 8 | **.995** .91 .78 .56 .345 | 1.00 | 1.00 / .99 | .92 / .97 |
| 9 | .935 .845 .70 .55 .23 | .985 | 1.00 / .94 | .81 / .89 |

**Predictions (05:12):**
- Q1 (1–3 of seeds 4–9 reach ≥ .95 at depth 3): **FAILED, on the good side.** 4 of 6 pass (5, 6, 7, 8); 9 at .935 just misses; 4 fails. Over all nine seeds of D: 5 of 9 pass.
- Q2 (training score ≥ .9 at step 2,000 sorts the seeds): **1 error in 9.** Seed 7 passes from .86. Every other seed is sorted right, seed 9 (.89, fails) included.
- Q3 (every failing seed shows the "off above height 1" pattern on plain trees): **held for 3 of 4.** Seeds 1, 3, 4 have exactly the same plain scores (.880 .770 .625 .330 .170). Seed 9 does not (plain 1.00 at depth 3); it misses at depth 3 for another reason.

**Reading.**
1. **Two families.**
   - **3 of 9 seeds (1, 3, 4) never learn to pass "off" above the lowest level.** They are clearly separated early: training score ≤ .59 at step 1,000. Every other seed is ≥ .81.
   - **The other 6 reach .935–.995 at 8 inputs.** Five of them are at the bar. Four of these share one smaller fixed pattern on plain trees (exactly 1.00 .995 .99 .95 .94), so another rare case is still missed at height.
2. **So a recipe for the part:** train, look at step 1,000, and restart any seed below .8. Among the six seeds that survive that screen, 5 reach the bar at 8 inputs. On these nine seeds the recipe is about 5 in 6. That is not "every seed", but it is the first twist-tree recipe that gives exact parts more often than not.
3. **Growing remains a bonus, not met:** at 128 inputs the passing seeds give .07–.535.
4. Worst start is within .03 of the plain start in 9 of 9 seeds at depth 3 (seed 9 is better from the worst start: .985 against .935). No volume remembers its start.

**Next (owner to choose):**
- the PARTS.md line for the twist tree: "near ready with a step-1,000 screen";
- attack the "off" family directly (makes the screen unnecessary);
- or move on to the basic volumes plan (`ribbon/PLAN_basic_volumes.md`).

9 runs.

## 2026-12-08 06:05 — A bug whose whole controller is trained volume parts: part list and wiring (proposal, before training)

**Owner's ask (via the project chat):** a simple crawler whose controller is built only from trained volume parts, with no hand-written glue beyond ports; it should move purposefully in a simple arena and still work with an added segment, without retraining. New folder `bug/`. Reuses the gait-wave thread's `ribbon/gait.py` unchanged (copied from branch `claude/project-thread-pr6u79`; its parts are not trained there yet, so I train the ones the bug needs with its chosen recipe and will swap in its own when they land).

**Body:** `walk/milli.py` (segments with one leg pair each, friction physics), 4 segments to train, tested at 4 / 5 / 6 / 8. One volume tick = one physics step (DT 0.02 s).

**Hand check first (`bug/handcheck.py`, hand rules only, to pick the teacher rules; not parts).** Alternating gait (left/right and neighbouring segments in antiphase) from an invert wave, LAG 1, period P ticks, with a reflex leg rule (foot down while its wave is > 0; swing back while down, forward while up, pulled to the centre): 4 segments, P 16 / 20 / 24 / 32: 19.2 / 20.0 / 19.0 / 16.1 m in 10 s; 3 segments 21–23 m; 6 segments 12–16 m. Steering by stroke size (inner side's stroke × (1 − 1.5 s)): s = ±0.5 turns 4.6 rad in 10 s, s = ±1 spins on the spot (9.1 rad, 1.1 m). Bending the body joints also steers (2.8 rad at s = 0.5) but more weakly; not used.

**Parts (each a trained volume; 3 seeds each):**

| Part | Shape | In | Out | Trained on |
|---|---|---|---|---|
| **Wave** (gait.py `invert`, ported) | open chain, one slice per segment | head: the clock line | each slice: the previous slice's wave, turned over, 1 tick later | gait.py recipe `_l1n12` (sine, LAG 1, 12 segments) |
| **Clock** | the **same wave part closed into a ring** of an odd number of slices (one more "turn over" per round than an even ring) | a one-tick kick at birth | a steady wave, period ≈ 2 × slices ticks (11 slices ≈ 22 ticks) | nothing new if it works (ring oscillator, PLAN_basic_volumes item 1, clock case); fallback: train the ring on the oscillation |
| **Cord** (relay) | open chain, one slice per segment | head: the steer line | each slice: the previous slice's value 1 tick later, including steady values | gait.py framework, new job `relay` (slow random steps and ramps) |
| **Leg** | short ribbon (2 slices × 16 points) | own segment's wave, own segment's steer, the leg's swing angle and lift | swing and lift speed of that leg | imitation of the reflex teacher above on simulated walks, then corrected on its own walks (DAgger, 2 rounds) |
| **Seek** | short ribbon | 2 food eyes (forage.py eyes, ±45°, 15 m) | steer line in [−1, 1] | imitation of a turn-toward-food teacher (s = clip(2(L − R)), a slow search turn when nothing is seen) |

**Operations used:** **reflect** for the right legs: the same leg part with the wave and steer input gains negated (PARTS.md, operations). Ring closure for the clock.

**Wiring (all through ports; a port here = one part's read-out fed unchanged into another part's input channel, or the two-slice frozen port of gait.py inside a chain):**
- clock read-out → wave head;
- eyes → seek → cord head;
- per segment i: wave slice i and cord slice i → leg part (left) and its reflection (right) → leg muscles; leg angle and lift → back into the leg part.
- The body's wave chain is two pieces joined through the gait port (so the demo contains a chain join).

**Adding a segment** = one more slice of the wave and cord parts plus one more pair of leg parts. Nothing is retrained.

**Arena:** circle of radius 20 m, 10 food items (eaten within 1.5 m of the head, a new one appears elsewhere), 60 s, 30 worlds, the same for every condition. Baselines: straight walker (steer 0), random-turn walker, the same body run by the hand teacher rules (ceiling), and the bug with the seek part silenced.

**Predictions:**
- B1. Every part learns: wave and cord follow 12 trained slices (RMSE < .25) in 3/3 seeds; the leg part walks a 4-segment body ≥ 70% as far as the teacher in 3/3; seek matches its teacher to ≤ .1 RMSE.
- B2. The odd ring oscillates on its own for ≥ 2,000 ticks with a period within 10% of 2 × slices in ≥ 2 of 3 seeds. (Risk: it decays to silence; then the fallback.)
- B3. The assembled bug eats ≥ 2× the food of the straight and random walkers, and ≥ 60% of the hand-teacher bug, in each of 3 seed-matched bugs.
- B4. With 5 and 6 segments (no retraining) it still eats ≥ 2× the baselines; at 8 segments it still walks but eats less (the teacher itself is slower on long bodies: 12–16 m against 19 m).

## 2026-12-08 07:30 — The bug runs on trained parts only: eats as much food as its hand-rule twin and keeps working with 5, 6 and 8 segments, no retraining

**What was built (`bug/`, plan in 06:05).** A millipede body (`walk/milli.py`) run entirely by frozen, trained volume parts joined through ports. Code: `bug/vol.py` (step-by-step ribbon runner; checked equal to `gait.run_t`, max difference 2e-7), `bug/cord.py`, `bug/leg.py`, `bug/seek.py`, `bug/bug.py` (assembly, clock test, arena), `bug/plot.py`, `bug/handcheck.py` (teacher rules only). Logs in `bug/logs/`.

**Parts (3 seeds each unless said):**
- **Wave:** the gait-wave thread's `invert` ported parts, round 1 (`_l1n12`, branch `claude/project-thread-pr6u79`; I trained the same recipe here first and then took that thread's files). Seed 1 fails alone (that thread's result); seeds 2 and 3 follow to 96 segments.
- **Clock:** **no new part.** The wave part closed into a ring of n slices (odd count flips the sign once per round) and kicked once at birth with a half sine of n ticks. `python bug.py clock`, 3,000 ticks (`bug/results/clock_l1n12.json`): seeds 2 and 3, rings of 9 / 11 / 13: period exactly 18 / 22 / 26 = 2n, amplitude 0.99–1.10, no drift. Seed 1 (failed part): silence. The body reference part closed into an even ring with a full-sine kick also keeps time (period n for 16, 20, 24; amplitude 0.99–1.03; 1 part).
- **Cord** (relay, steer line head → tail; `cord.py`, 4,000 steps): all slices followed at 6 / 12 / 24 in 3/3; at 96: .47 / .38 / .88. A held 0.3 arrives at slice 8 as .29 / .41 / .30.
- **Leg** (`leg.py`; 2 slices × 16 points, 4 in, 2 out; imitation then 2 rounds of correction on its own walks, 1,500 steps each): walks as far as its teacher or further in 3/3 (4 segments, 10 s: 20.7 / 20.9 / 21.3 m, teacher 19.9) and turns somewhat more than the teacher (s = +0.5: 5.5–5.9 rad, teacher 4.9). Untrained body lengths: 8 segments 22.5–23.5 m (teacher 15.0). Right legs run the reflected part.
- **Seek** (`seek.py`; 2 eyes → steer): v1 RMSE .067 / .068 / .067 against its teacher on 4× longer sequences, but in the dark it gives 0.06–0.10 instead of the teacher's 0.30 (darkness was rare in training). v2 (`DARK=0.5 SUF=_dark`, dark stretches of 10–60 ticks in half the sequences): RMSE .062 / .068 / .047, dark output .26 / .22 / .28.

**Wiring:** clock read-out → wave head; eyes → seek → cord head; wave slice i and cord slice i → the leg part of both legs of segment i; leg angle and lift → leg part. The wave chain is two pieces joined by gait.py's two-slice port. One tick per physics step (0.02 s).

**The limb port** (asked by the tentacle-porting thread): each tick the body gives a limb y (the wave at its segment, a sine line in [−1, 1], period 16–28 ticks), s (the steer line at its segment, > 0 = turn left), its own swing angle / AMAX and lift 2h − 1; the limb returns swing speed and lift speed in [−1, 1]. Right limbs are the reflected part (input gains on y and s negated). Read-outs are handed over unchanged on the next tick.

**Arena** (`python bug.py arena`, `SUF=_dark` for v2): circle of radius 20 m, 10 food items, eat within 1.5 m of the head (a new one appears elsewhere), 60 s, 30 worlds, the same worlds for every condition. A bug is named by the seeds of its (wave + clock, cord, leg, seek); `3111` borrows wave seed 3 because wave seed 1 failed. Food eaten per minute, mean over 30 worlds (sd):

| segments | 2222 | 3333 | 3111 | 1111 (failed wave) | hand rules | straight | random turns |
|---|---|---|---|---|---|---|---|
| v1 seek, 4 | 7.8 (5.5) | 10.7 (5.5) | 9.7 (6.1) | 0.2 | 13.8 (3.0) | 0.7 | 0.7 |
| v2 seek, 4 | **12.9** (3.3) | **15.0** (2.8) | **14.6** (2.9) | – | 13.8 | 0.7 | 0.7 |
| v2 seek, 5 | 12.2 (4.0) | 13.9 (3.4) | 13.1 (3.3) | – | 12.7 (2.5) | 0.7 | 0.6 |
| v2 seek, 6 | 11.5 (4.0) | 12.9 (3.1) | 11.8 (3.5) | – | 10.5 (2.8) | 0.7 | 0.7 |
| v2 seek, 8 | 8.2 (4.0) | 9.5 (2.9) | 8.2 (3.5) | – | 7.7 (2.0) | 0.7 | 0.7 |

(v1 also at 5 / 6 / 8 segments: 7.4–9.6 / 7.4–7.5 / 6.3–7.1; `bug/results/arena_l1n12_ns*.json`. Baselines and hand rules are the same runs for v1 and v2.) Paths in one world: `bug/results/bug_paths_dark.png` (an earlier v1 version of this figure was overwritten before it was kept; in it the v1 bug ate 7 and then walked out of the arena once no food was in sight).

**Predictions (06:05):**
- B1 (every part learns): **held for the parts trained here** (cord, leg, seek 3/3). The wave part is 2/3 (the gait thread's seed 1 fails).
- B2 (odd ring keeps time ≥ 2,000 ticks, period within 10% of 2n, ≥ 2 of 3): **held**, 2 of 3 and exact; the third is the failed wave part.
- B3 (≥ 2× straight and random, ≥ 60% of the hand-rule bug, in each of 3 bugs): v1: 2× held (≥ 11×), 60% held for 2 of 3 (2222 at 57%). **v2: held for 3 of 3** (94–108% of the hand-rule bug, about 20× the walkers).
- B4 (5 and 6 segments ≥ 2× baselines; 8 still walks, eats less): **held.** With more segments the parts bug matches or beats the hand-rule bug (6: 11.5–12.9 against 10.5; 8: 8.2–9.5 against 7.7), because the leg part walks faster on long bodies than its teacher.

**Odd or worth knowing:**
1. **A chain part is also a clock.** The gait wave part closed into a ring gives the bug's rhythm without any new training. But this is not automatic: the gait thread's round-2 parts (`_l1n24`, trained on 24 segments with up to 3 ports, better chains to 96) are worse clocks (`clock_l1n24.json`): seed 2 decays to silence at rings 9–13, seed 3 holds at ring 9 but jumps to a harmonic at 11 and 13 (period 10.9 and 5.2 instead of 22 and 26); seed 1 failed. A slight loss per slice does not matter in a driven chain but compounds in a ring. So the bug keeps round-1 parts. A "ring test" would be a cheap extra datasheet check for any chain part.
2. **The first failure was a part's training range, not the wiring:** the v1 seek part was never shown long darkness, so its search turn was a third of the teacher's and the bug walked off when food was out of sight. Retraining that one part (no other change) brought the bug from 57–78% to 94–108% of the hand-rule bug.
3. The leg part, taught by imitation, walks long bodies better than its own teacher (8 segments: 23 m against 15 m). Not looked into yet.
4. The arena has no walls or obstacles and the seek part has no wall sense; "moves purposefully" here means finding food and searching when none is seen.

**Next (owner to choose):** obstacles plus an antenna part (and a part that merges two steer lines, so a second sense joins by port rather than by a sum); the tentacle as a limb on the same port; or swapping parts across seeds at random (every bug here is seed-matched except 3111).

30 worlds × 3 bugs × 4 body lengths per arena version; parts 3 seeds each (wave 3, of which 2 work).
