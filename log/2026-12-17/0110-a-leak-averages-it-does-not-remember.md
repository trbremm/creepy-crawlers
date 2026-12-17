## 2026-12-17 01:10 — A leak averages it does not remember

<!-- Lookup for this title (python lookup.py <words> for more):
  reflex L13 (you changed added line matches ~latch|pulse|window) Small leaky cells make one smooth monotone kink; window, latch-with-reset and pulse-stretcher cells failed (0/9, 0/3, 0/12). **Do:** split a two-kink job into one-kink parts (two c
  reflex L98 (you changed added line matches ~product|mult_|correlat|times) A product needs a twist or time: arrow ports cannot (3 seeds); as phases, two opposite twists give a·b in 1 tick, a seam on one the other products; a count takes K ticks for 1/K, d
  reflex L15 (you changed added line matches ~chooser?|CHOOSE) No ring school has learned to pick one of several equal peaks (GAP, CHOOSE 0/8; chooser ring picks only while running hot). **Do:** do not re-run a choosing school without a new in
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Predictions: `log/2026-12-17/0108-prediction-does-slow-tissue-hold-what-the-fast.md`.
Evidence: `chorus-slow/README.md`, `chorus-slow/slow.json`.

## What was done

1. **The genome word.** `needs[].patience_ticks` registered in `genome/words.json`
   (body-card dialect, kind `need`, int, unit ticks, trial): how long the evidence for a
   need must still be available. `autobrain/design.py` reads it as rule **G6**: above
   `WINDOW_TICKS = 8` it grows a holding line (`does="hold"`, the shelf's hold job) on an
   internal port, and the card says how long, never how slow. The owner asked for seams
   to modulate it, so the holding time is folded into two coprime ring pitches whose
   re-entry is exactly the asked number of ticks (`vernier/grow.py`, L142): patience 30
   gives rings 5 and 6, 11 cells, entries [0, 0], and the beat can be said back.

   Scorecard (`python genome/check.py --admit patience_ticks`): G1, G2, G3, G7, G8 yes;
   G4 n/a (the sheet does not state the word back); G5 and G6 pass after `--bless`; G9
   missing. Verdict trial. It is on three cards: pillbug (stone, 30 ticks), libbug (food,
   20) and bolt (thumper, 50; bolt's card is outside the designer's core, so it does not
   count toward G8). `golden.json` moved for pillbug and libbug only, by one line each,
   and the diff is the review.

2. **The remedy, measured.** One leak a point, both levels pulsed.

| leak | arm | fast level | slow level (every 16 ticks) |
| --- | --- | --- | --- |
| 0.3 | fast | 10.19 +- 0.21 | 0.13 +- 0.04 |
| 0.3 | slow | 4.45 +- 0.11 | 0.54 +- 0.07 |
| 0.3 | mixed | 10.05 +- 0.32 | 0.38 +- 0.04 |
| 0.3 | mixed_shuffled | 8.92 +- 0.61 | 0.37 +- 0.10 |
| 0.05 | slow | 1.61 +- 0.07 | 0.30 +- 0.02 |
| 0.05 | mixed | 8.92 +- 0.37 | 0.29 +- 0.02 |
| 0.05 | mixed_shuffled | 7.87 +- 0.71 | 0.56 +- 0.04 |

**P3 failed: slower points do not hold a pulsed slow level.** The best any arm manages is
0.54 of 20, and it costs more than half the fast level. **P4 failed too**: scattering the
slow points does as well as gathering them into a region, so slow tissue is not about
places. P1 and P2 held.

A leak is an integrator, not a memory: it averages its input, and averaging cannot keep
two events apart. That is the whole result, and it kills "slower tissue" in the sense of
slower points.

## What this does to the word

The registry row's `lacks` now carries the failed remedy, so the next worker sees it
before trying it again. The word itself stands: the *need* it expresses is real and
measured (the 8-tick window), and the designer's ring derivation is a different mechanism
from the leak, because a re-entry delays rather than averages.

## Next

Build the holding line as actual rings with a seam, through the scalar engine that
already runs the vernier beats, and ask whether it keeps a level whose steps are 30 ticks
apart. Nothing in the volume line can do that today. If it can, `patience_ticks` has its
mechanism and the word can go for G9.
