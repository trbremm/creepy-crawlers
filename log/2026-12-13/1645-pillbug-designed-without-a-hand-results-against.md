## 2026-12-13 16:45 — Pillbug designed without a hand: results against the hand design

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L110 Lessons run as design rules: from the fish's senses, actions and needs, a rule-only designer rebuilt the hand sheet (8/8 lines) and two-cords plan (5 clashes pass). The door alone picked a turn p
  lesson L118 A whole creature resampled at any density (or jittered at 1x) starves, but lives again if every part settles its links toward its own 1x self after one remembered day: 76-97% of the exact bug's f
  lesson L61 A design trick can hide a range adapter: the fish's shared cord passed and two relay cords failed (v = 1.0 fell to .70) only because the share's gain kept signals in the relay's schooled range. **
  reflex L03 (you changed added line matches ~fsum_|sum_avg) Shelf parts fail far below their schooled input range: the adders ran cold (inputs 5-25x too small), so their floor error dominated. **Do:** read the schooled range off the datashe
  reflex L09 (you changed pillbug/school_designed.py) Exact-rule controls inside the board show which skill is missing before any school is run (exact leak 17.2 vs exact delay 13.7 food). **Do:** put the ideal version of each candidat
  reflex L10 (you changed pillbug/school_designed.py) When an experiment surprises you, the next job is often already on the shelf or is a smaller operation another creature needs. **Do:** run `python lookup.py` on the operation, not 
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Follows the prediction entry LOG 2026-12-13 16:28. Session claude:in2zza. Evidence here is a **live body** (the pillbug simulator, movement changes the next sensation), plus isolated clashes on the want lines. No sub-agents: design, test and treasurer judgments come from one agent.

## Answer

The designer can write the pillbug's wants from its body card, and the result walks and rolls to the shelter as often as the hand design and on a little less energy. It needed three things from a person: six new rules for this kind of body, the body card itself, and the lowering to a runnable brain. The most instructive part was a failure: with the costs I typed on the card the designed pillbug starved on gravel; when the designer measured the costs on the body instead, the same rule rediscovered the hand design's "open up for gravel".

## What was built (files)

- `autobrain/bodies/pillbug.body.json` (typed costs), `pillbug_motor.body.json` (costs measured by `pillbug/cost-probe.mjs` through `pillbug/measure-card.py`), `pillbug*.hand.json` (the hand design as want lines, written after the designer ran).
- `autobrain/gaits.py`: rules G1c (arrow sense -> turn toward), G7 (keep off), G8 (gaits + cost table -> choose; cue = the sense of the cost's cause, threshold = arithmetic on the costs), G9 (hold), G10 (arrive), G11 (lead sense), blind costs -> oracle test order, C6 (a clash row per sensed cost cause, added after the wrong-build count). Hooked into `autobrain/design.py` for cards with more than one gait.
- `docs/pillbug/designed.mjs`: the six head lines as exact rules or schooled cells; `designed-numbers.mjs` generated from the designer's output (`pillbug/designed-export.py`); `designed-cells.mjs` from `pillbug/school_designed.py` (gait and keep_off as field cells, same cell and mixed-density school as `pillbug/school.py`, teachers = the designer's rules, seeds 1-3, numpy).
- `docs/pillbug/sim.mjs`: opt-in `brain` (replaces the seek and roll wants and the steer; shell, drive and leg reflexes unchanged). Toy: "Wants designed: By hand / From the body card". Default unchanged.
- Probes: `pillbug/designed-probe.mjs` (arenas x densities x 6 fresh worlds 1301-1811 x 3 board seeds = 18 trips per cell), `pillbug/designed-clash.mjs`.

## Stage by stage

1. **Designer as merged:** 3 want lines (clock, wave, step). Nothing for the shelter, stones, gait or arriving.
2. **With the six rules (written blind):** 9 lines. Plan: 8 shelf picks, 1 gap (arrive), 2 compiler work orders (ring of 7 field clocks, chain of 7 field waves). The door again picked `seek_v3_s1` for the turn line, a part that reads two eyes, not an arrow: L110's finding repeats on a third body.
3. **Typed costs (roll 0.095 per m, +0.075 on gravel, walk 0.19, curl 0.045):** the rule says roll whenever more than 0.47 m is left and never open for gravel. Prediction P1 held exactly.
4. **Measured costs (motor bill):** rolling on gravel costs 4.55 per m, not 0.17 (0 of 9 forced gravel rolls reached the shelter). The same rule now opens for gravel.

## Numbers

Arrivals of 18 and mean energy of the trips that arrived, 16 points per ring (1x). "Motor bill" is the toy's energy model (BOLT's motors, PR 306/329); "flat bill" is the older per-metre table.

Motor bill:

| arena | hand | designed, typed costs | designed, measured costs | measured, schooled cells |
|---|---|---|---|---|
| smooth | 18/18 · 0.295 | 18/18 · 0.263 | 18/18 · 0.263 | 18/18 · 0.263 |
| mixed (gravel stripe) | 18/18 · 0.526 | **0/18** | 18/18 · 0.509 | 18/18 · 0.503 |
| gravel | 18/18 · 0.436 | 18/18 · 0.436 | 18/18 · 0.436 | 18/18 · 0.436 |
| hills | 18/18 · 0.545 | 18/18 · 0.530 | 18/18 · 0.530 | 18/18 · 0.530 |
| ramp | 18/18 · 0.626 | 18/18 · 0.632 | 18/18 · 0.632 | 18/18 · 0.632 |
| stones | 16/18 · 0.763 | **0/18** | 18/18 · 0.722 | 17/18 · 0.707 |

Flat bill:

| arena | hand | designed, typed costs | designed, measured costs | measured, schooled cells |
|---|---|---|---|---|
| smooth | 18/18 · 0.288 | 18/18 · 0.270 | 18/18 · 0.270 | 18/18 · 0.270 |
| mixed | 18/18 · 0.406 | 18/18 · 0.320 | 18/18 · 0.390 | 18/18 · 0.391 |
| gravel | 18/18 · 0.436 | 18/18 · 0.436 | 18/18 · 0.436 | 18/18 · 0.436 |
| hills | 18/18 · 0.342 | 18/18 · 0.319 | 18/18 · 0.319 | 18/18 · 0.318 |
| ramp | 18/18 · 0.290 | 18/18 · 0.269 | 18/18 · 0.269 | 18/18 · 0.269 |
| stones | 17/18 · 0.612 | 18/18 · 0.319 | 18/18 · 0.483 | 18/18 · 0.488 |

Density, motor bill, arrivals of 18 at 8 / 16 / 32 / 48 points per ring (1/2x, 1x, 2x, 3x):

| arena | hand | designed rules | schooled cells |
|---|---|---|---|
| smooth, mixed, gravel, hills, ramp | 18 / 18 / 18 / 18 each | 18 / 18 / 18 / 18 each | 18 / 18 / 18 / 18 each |
| stones | 9 / 16 / 10 / 10 | 17 / 18 / 18 / 17 | 14 / 17 / 16 / 17 |

Totals over the 432 trips: hand 405, designed rules 430, schooled cells 424. Cell school error (RMSE against the designer's rule at 8-48 points): gait .046-.074, keep_off .006-.039.

Trips are also faster (smooth 4.1 s against 6.2 s; uneven 14.2 against 14.7) because the designed pillbug rolls right into the shelter and opens there, where the hand design slows down and walks the last 0.35 m.

**Where the designed one is worse.** It bumps stones more: 46 (rules) and 51 (cells) stone contacts per trip against 39 for the hand design over all densities, and at 1x under the motor bill 42 against 0.2. Its keep-off line has no memory: it turns away only while a whisker is pressed, then turns back into the stone. The hand design's turn is a leaky state that fades after the stone is cleared. On the ramp it spends 1% more (0.632 against 0.626).

## Clashes and wrong builds

`node pillbug/designed-clash.mjs` runs the generated sheet's clash rows for the six head lines (15 rows after C6).

- Designed rules: 15 of 15. Schooled cells: 12 of 15 at every seed and density; the 3 misses are all on gait (0.15-0.19 where the band says at most 0.1, and two values a few hundredths below 0). The latch after it (on above .75, off below .25) is why the body does not notice.
- The hand pillbug's own parts read at the same ports: 7 of 15. It agrees on every sign and on the gait decisions (far and smooth .81-.84, near .18-.20, gravel 0), and misses the designer's bands: its turn away tops out at 0.65 where the sheet asks at least 1, its "go" is .87-.89 where the sheet asks .9, and its shell cell does not hold a half-way want. The bands are the designer's templates, not judgments (same as the fish: a generated band failed the hand board).
- Wrong builds of the designed head caught: **11 of 15 at first; the two "gait ignores the ground" builds passed every clash**, which is the very mistake that starved the bug. After rule C6 (a row per sensed cost cause): 13 of 15. Still missed: keep-off at half gain (sits on the band's edge) and keep-off from the front whiskers only.

## Line by line against the hand design

| hand line | by | designed line | verdict |
|---|---|---|---|
| steer = angle of the scent arrow | hand op | turn (G1c), same op | same |
| turn away from stones | cell `avoid`, leaky memory, clock input | keep_off (G7): right minus left pressure, gain 2 | function recovered; **no memory, worse on stones** |
| sum of the two | hand op | steer_sum | same |
| roll want from scent, need, tiredness, feelers, contact | cell `roll` on a formula with 7 typed numbers | gait (G8, G11): distance from scent, ground from feelers then contact, numbers from the cost table | same decisions with measured costs; **does not read need or tiredness** (not on my card) |
| seek: slow near the shelter, scale with need, stop under cover | cell `seek` | arrive (G10): 1 - cover | only the stop recovered |
| shell reflex with own closure and speed (brakes before opening) | cell `shell` | commit (G9), then the same shell cell | reused; the latch is extra |
| drive | cell `drive` | reused | not designed |
| clock: a phase that advances with walking power | hand op | clock ring of 7 + wave chain | planned, not run: 2 compiler work orders |
| leg step with a computed phase offset per segment | hand op + cell `leg` | step (shelf `leg_s3` + half turn) | planned; the toy runs the pillbug's own leg cell |

`design.py` counts 2 of 9 hand lines identical in function and wiring (turn, steer_sum). By function 6 of 9 are recovered.

## Predictions against results

- P1 (rule from typed costs: roll beyond 0.47 m, never open for gravel): held.
- P2 (if gravel has a cost not on the card, the designed one loses there): held, and worse than predicted: 0 of 18 on mixed and stones under the motor bill. Under the flat bill the typed design wins (mixed 0.320 against 0.406), so the hand design's texture cue is right only because of a cost the flat table understates 27 times.
- P3 (no gait switch on slopes; arrives as often): held (hills, ramp 18/18 at all densities).
- P4 (density matters only through the walking board): held for five arenas; stones vary 17-18 for the rules.
- H1 (what the hand design contains): held, except I did not foresee the need-for-cover and tiredness inputs or the braking shell.
- H2 (steering, walking and stones recovered; gait with a different cue rule): held in function; "stones" recovered without its memory.
- H3 (what still needs a person): the costs turned out to be measurable; the lowering and the card still need a person.

## What the designer could not do by itself

1. **Write the card.** I listed 8 senses and missed two the hand design uses (need for cover, tiredness), because they are states of the body, not receptors.
2. **Know a number is wrong.** Nothing flagged the typed gravel cost. Only the body did, after the design. Measuring the card's costs by forcing each gait over each ground fixes this case and needs no person (9 trips per number).
3. **Give keep-off a memory.** No rule says "a touch should outlast the contact". The hand design's leaky state came from watching the bug hit stones.
4. **Lower to a runnable brain.** The compiler has no pillbug lowering; the six head lines were written into `designed.mjs` by me, one function per sheet line. The walking lines are two work orders.
5. **Pick the turn part.** The door chose a two-eye part for an arrow port (L110 again).

## Hand-written parts in the designed pillbug (named)

turn (angle of an arrow), steer_sum (sum and clip), commit (latch), arrive (1 - cover): exact ops. gait and keep_off: schooled cells whose teacher is the designer's rule. Reused from the hand pillbug unchanged: shell, drive, leg cells, the phase clock, the walking dead band.

## Effort

About 20 minutes by the container clock (16:27 to 16:47), no training beyond 14 s of cell school, probes about 4 minutes in total. Treasurer note: the gravel failure was worth more than the wins; it was found by running both bills, which cost 25 s.

## Next

- A keep-off with memory by rule (a hold after a touch, as G9 holds a gait), then the stones arena again.
- Put need and tiredness on the card and see what G2 (arousal) does with them.
- Ask the compiler thread for the ring-of-7 clock and chain-of-7 wave so the walking lines can run as designed.
- A second reader for the generated bands (the hand parts fail 8 rows on bands, none on sign).

## Lesson

L144 merges L120 (energy line, LOG 2026-12-13 15:08: a cost the want cannot sense moves the reserve, not the choice; a felt second-order load switched the gait only if both gaits felt it) with this entry's finding (a cost typed wrong on the card starves the designed bug; measure it on the body). LESSONS.md is at its cap of 80, so the two pillbug cost lessons share a line. Main had meanwhile merged L111 into L110 (rules per body plan); the pillbug is a third body for that lesson: 3 of 9 lines before new rules.
