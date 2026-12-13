## 2026-12-13 01:30 — Event cell school: a pulse stretcher for brief events


Thread "Replace handwritten parts with trained ones". This follows the failed meal one-shot (log 2026-12-12 22:44, step b): 1-tick events are shorter than the compare part's ~3-tick settling.

**Skill and port.** The event cell takes a brief signed event e on its field slice (1–3 ticks, size .3–1) over noise and drift up to .1. It outputs arrow x = the event's sign for HOLD = 3 ticks from onset, LAG ticks late (one per part slice), and 0 otherwise. A new event restarts it. The bar comes from the consumer, the ring bit (writes need ≥ 2 ticks at |c| ≥ .4; ignored at |c| ≤ .15): caught ≥ .98 and quiet ≥ .98 at 1x–3x.

**School.** `library/event_school.py`: 16-point part, averaged links, density 0.5–3x after 300 steps at 1x, jitter .05, port noise, 3,000 steps. Arms: NP=1 (cell [F, P]) and NP=2 ([F, P, P]), seeds 1–3 each. Six runs in parallel.

**Prediction.** NP=1 catches most events but is too slow to rise on 1-tick pulses at size .3: caught .9–.97. NP=2 has more room to sharpen and passes in 2/3 or 3/3 seeds. Quiet passes in both arms. ½x fails, as for every 16-point part. **What would change my mind:** if NP=1 passes, depth is not needed. If neither passes, the problem is the event's energy (size × width), not the cell; a gain on the field (GIN) would be the next arm.

**Then.** Rebuild the meal one-shot with event cells on set and reset. Count the share of meals that give 14–22 down ticks against the .00–1.0 of step (b).

### Results: 0/12. The event cell does not train, and a geometric stretcher does not save the one-shot (02:05)

`NP=1|2 [GIN=4] SEED=1|2|3 python library/event_school.py`, 3,000 steps each. Scores are in `library/results/event_p*_s*.json` and the parts are removed from the shelf. Caught / quiet:

| arm | seed 1 (1x) | seed 2 (1x) | seed 3 (1x) | 2x–3x |
|---|---|---|---|---|
| NP=1, GIN=1 | .76 / .80 | .80 / .77 | .80 / .75 | same range |
| NP=2, GIN=1 | .84 / .85 | .83 / .74 | .92 / .80 | .77–.89 / .79–.85 |
| NP=1, GIN=4 | .67 / .96 | .77 / .80 | .76 / .91 | same range |
| NP=2, GIN=4 | .66 / .86 | .76 / .90 | .85 / .92 | same range |

Bar: .98 / .98. **Prediction wrong**: NP=2 did not pass in any seed. Impulse response of the best cell (NP=2, s3, 1x):
- A 1-tick event gives 2 ticks at +.4–.65, then a negative undershoot. It never holds for 3 ticks.
- A 3-tick event gives 4 ticks, so the output follows the input's width.
- A steady .1 drift gives a steady +.17, where it should give 0.

So the cell learned a smooth feed-through filter, the same lesson as the window cell (log 2134). Small leaky cells settle on smooth monotone responses. They do not make thresholds, boxes or holds on their own.

**Geometric stretcher.** The meal line already spreads a pulse over successive slices. So I wrote the bit directly from the line: c = g × (sum of the first 3 slices − sum of the last 3), with no compare part on the writes. Share of meals with 14–22 down ticks, first meal / second meal, seeds 1–3:
- g = 1, 1x: .75 / .00 in every seed (median 16 / 81 ticks).
- g = 1, 2x–3x: .25–.50 on the first meal.
- g = 2 and 3: worse, with holds of 50–130 ticks.

**Why it fails.** Second meals mostly never reset, and more gain makes holds longer. That points to repeated sets from the line itself (echoes or residue in the early slices) rather than a weak reset. I have not confirmed this.

**What this rules out.** Neither a trained 16-point cell (12 runs) nor wiring around the relay line and ring bit gives a reliable one-shot at 1x–3x. The meal burst stays a hand spike maker.

**Not tried.**
- A field part (`FIELD=1`), which resamples the part at each density.
- A two-cell split (an edge detector, then a hold), following the comparator lesson that one kink per part works.
- Tracing the line's echo.

I stop this line here. The next thing to try is the two-cell split, because that is what worked for the latch.
