## 2026-12-13 02:31 — Event stretcher and meal burst from shelf parts, no training


Thread "Replace handwritten parts with trained ones" (claude:b88n99), rank 2 (drives' spike makers), after the event cell failed 0/12
(log 01:30). Person asleep; coordinator asked to carry on with the event cell and note BOLT taps / rhythm reader in the debt channel.

**Idea.** The event cell failed because a small leaky cell learns a smooth feed-through filter. Split the job by OPERATION instead:
a shelf relay LINE does the remembering (a pulse travels slice by slice), the front-half-minus-back-half sum of the line is a high-pass
(a pulse lights the front for ~3 ticks, then the back cancels it; a slow drift lights both halves alike), and one copy of the trained
compare part (log 21:34) does the one kink: s(d, .2). No training.

**Code.** `library/stretch.py` (Stretcher, test; `python library/stretch.py` -> `library/results/stretch_L6_th0.2.json`).
`decide/integrator.py`: `MealBurst` (stretcher on 'ate' sets the ring bit and enters a delay line of L = HNS x EAT_E - 2 = 16 relay
slices; a second stretcher on the line's end resets it; held > .5 by a compare copy = one hunger DOWN tick), `HMEAL=1` in `Drives`,
`python decide/integrator.py meal` -> `decide/results/meal_burst.json`. `decide/latch_eval.py`: an arm may set env ('bit|HMEAL=1'),
REF names the paired arm.

**Predictions** (written before the meadow run, in the checklist): spaced meals exact; a second meal while the first is held lost (a
one-shot cannot add); meadow tie on the hand board, small loss on the dial if close meals are common.

**1. Stretcher alone** (unsigned pulses 1-3 ticks over noise and drift <= .1; 2 draws x 128 lines x 400 ticks per density; caught =
>= 2 ticks >= .7 within 8 ticks; quiet = <= .15 away from events):

| relay + compare | big (>= .5) 1x / 2x / 3x | small (.3-.5) 1x-3x | quiet 1x-3x | ½x big / quiet |
|---|---|---|---|---|
| relay_avg_s2 + s1 | .973 / .977 / .974 | .72-.80 | .964-.981 | .62 / .42 ✗ |
| relay_avg_s2 + s2 | .974 / .980 / .977 | .79-.85 | .964-.983 | .90 / .92 |
| relay_avg_s2 + s3 | .974 / .978 / .974 | .76-.81 | .958-.978 | .90 / .95 |
| relay_avg_s3 + s1..s3 | .945-.969 | .73-.88 | .971-.982 | s1 ✗, s2/s3 .90-.91 / .94-.95 |

Below the .98 bar the event school set, but every big pulse in the meadow ('ate' = 1) is big.

**2. Meal burst alone** (64 lanes x 600 ticks, compare seeds 1-3, target L + 2 = 18 down ticks per meal):
- spaced meals (L+15..L+80 apart): 1x-3x mean 16.7-19.0, sd .0-1.9, within ±4: .98-1.00 (all 9 seed x density cells), ½x .80-.99.
  False ticks before the first meal 0-0.25 per lane.
- close meals (half the gaps 3-15 ticks): a second meal while the bit is held is lost: total down ticks .51-.64 of target, all seeds.

**3. Meadow** (`DRIVES=chain HCLOCK=1 SEED=k TAG=_meal LATCHES="cmp:compare_g4_avg_s$k,cmp:compare_g4_avg_s$k|HMEAL=1"`, worlds
9000-9255, paired per world against the same board with the hand meal size; `decide/results/latch_eval_s{1,2,3}_meal.json`):

| board | ½x | 1x | 2x | 3x |
|---|---|---|---|---|
| hand | -0.28 ± .23 | -0.15 ± .28 | +0.18 ± .26 | -0.20 ± .27 |
| dial | -0.32 ± .27 | **-0.93 ± .30** | -0.26 ± .27 | -0.33 ± .27 |

(mean of 3 seeds' paired differences, points; ± = combined sem.) Hand board ties (-0.06 over 1x-3x). Dial loses (-0.5 over 1x-3x,
1x clearly). Close meals are common enough to matter: 13-14% of meadow meals come within 20 ticks of the last (5-6% within 10;
64 worlds, both boards), so hunger is undercounted by ~2-3 chain ticks per meal on average. The dial, which reads hunger as a pull,
is more sensitive to that than the hand board's threshold.

**Verdict ~.** The pulse stretcher from shelf parts works for large pulses (the event cell's job, 0/12 by training) and makes an exact
one-shot meal timer. It does not replace the hand meal size yet: a one-shot cannot add a second meal. Not submitted to the pool;
`HMEAL` stays off by default. Next for the meal: an additive burst (each stretched meal enters the line, the bit resets only when the
line is empty: reset = s(end arrival - sum of the rest of the line), a 1-kink compare), or two bursts alternating.
Debt note for the tap ear and the rhythm reader: `debt/research/2026-12-13-event-stretcher-from-shelf-parts-for-brief.md`.
