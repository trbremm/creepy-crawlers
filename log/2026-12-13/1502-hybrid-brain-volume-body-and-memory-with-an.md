## 2026-12-13 15:02 — Hybrid brain: volume body and memory with an attention hub (prediction)

Owner 14:01 UTC: `RESEARCH: a hybrid brain following the philosophy of this project`, after asking "Any potential for hybrid brain?" and my reply proposing a creature with a short memory strip and a schooled match part, scored against local-only links (this thread, 13:00-14:00).

**Reading.** Hybrid = the volume does everything with a place (senses, body, the memory strip), and one transformer-like operation, a content-weighted mean (attention), reaches across the strip. Following the project: the hub is not a black box but a **schooled field part** (the match) plus a **mean** (L72's ring-wide mean); every hand step is named as a scaffold.

**Lookup.** `python lookup.py memory recall cue / steer seek bearing / hub routing / recency forget`: nothing direct. Reused: L102 (a strip recalls in context; links must be wider than point gaps at ½x, so this strip uses 0.6 rad), L98 (a match is a product: a round ring reading harmonic 0 of tanh(q + k) hears |q + k|, which grows with q·k, so no twist should be needed; the part is schooled with tensorvol/product.py's ring, 4 slices, read-out harmonics 0-2), L72 (a ring-wide mean), L117 (behaviour survives growth, weights don't: not tested here), L50 (a chooser only pays if cases need incompatible actions: here every cue needs its own patch, so the fixed-best rule scores 1/4). Shelf memory parts (bit_ring_b4_s2) hold one bit, not a cue-to-place table.

**Design** (`hybrid/`). Arena with a nest and 4 food patches (bearings 0°, 90°, 180°, 270°). An episode is 16 trials with a fresh random pairing of 4 cue tokens to the 4 patches. Each trial starts at the nest: a cue is shown; in the first 4 trials (one per cue) the food is lit and the eye steers to it; afterwards the food is dark and the creature must walk to the patch it recalls; at the end of every trial the food's bearing is shown, and one strip slice is written with (cue, food bearing) on two perpendicular rings (L97). The strip moves one slice per trial (16 slices). Body: a point with heading and fixed speed, turning toward a desired bearing at most 25° per tick, with heading noise; success = reaching the right patch within 30 ticks. Scaffolds named: the eye's bearing, the end-of-trial reveal, the steering gain.

Arms for the recall (all with the same body):
- **H hybrid:** strip of 16m-point rings (link 0.6 rad), keys and values read by the port; weights from the schooled match part run on its own ring at the same density; answer = weighted mean of values.
- **E exact attention** (transformer control): exact arrows, weight exp(8(q·k - 1)).
- **L local only:** the decision hears only the last slice (one hop in one tick, L08).
- **N no memory:** head for a random patch.
Densities ½x, 1x, 2x, 3x; even and shaken (0.08 rad) points; 3 seeds of the match part; 200 episodes per cell; score on dark trials.

**Predictions.**
1. The match part schools to RMSE < 0.05 of its target on 3/3 seeds and holds ½x-3x on even rings (L98's C4 held a·b at ½x).
2. Dark-trial success: E ≈ 0.95+ (body noise only); H within 0.05 of E at 1x-3x even and shaken; ½x even within 0.10; L ≈ 0.25 + (share of trials whose cue repeats the previous one); N ≈ 0.25.
3. **Reversal** (two cues swap patches after trial 10, each shown once lit afterwards): with every match weighted equally (E and H without fading) the creature goes to the old patch (3 old memories outvote 1 new); letting the strip's own fading weight the past (each hop shrinks the arrow, so older memories count less, the volume's version of a transformer's distance penalty) turns it to the new patch. Prediction: success on swapped cues after reversal ≤ 0.35 without fading, ≥ 0.7 with fading; before reversal fading costs ≤ 0.05.
Change my mind: the match cannot be schooled from a round ring (then products do need the twist even for matching); H loses > 0.1 to E at 1x (the hub does not carry); fading does not beat equal weights after reversal (then geometry does not give recency for free).

## Result (15:45)

Runs: `SEEDS=1,2,3 python hybrid/match_school.py` (4000 steps, ~10 s each); `python hybrid/creature.py` and `REV=1 python hybrid/creature.py` (200 days per cell, arms E, Ed, H_flat, H_fade, L, N; 3 match seeds; ½x-3x; even and shaken); then `ARMS=H_fade4,H_first TAG=_more` and `REV=1 ARMS=Ed,H_fade4,H_first TAG=_more` (arms added after the first reversal result). Write-up and table: [hybrid/README.md](../../hybrid/README.md). Toy [docs/hybrid/](../../docs/hybrid/index.html): match part replay 3.3e-16; its own 100-day runs land within 0.01-0.06 of Python's numbers.

Against the predictions:
1. Match part: RMSE 0.012-0.050 at ½x-3x, 3/3 seeds. **As predicted**; no twist was needed (the ring hears |q + k|).
2. Dark trips: E 1.00; H 0.99-1.00 flat, 0.97-1.00 with fading; L 0.34-0.38; N 0.24. **As predicted** for H and N; L higher than my guess because a non-matching last slice gives near-zero weight and falls back to a random patch, which is right a quarter of the time on top of the repeats.
3. Reversal: equal weights go to the old place, **as predicted** (E 0.00, H 0.00-0.01; predicted ≤ 0.35). Fading by the strip: **prediction failed**, 0.25-0.32 (predicted ≥ 0.7). The strip fades about 16% per hop, too gently to let one new lesson outweigh three or more old ones. Ed (0.8 per slice) 0.37.
   Added after seeing this: fading to the 4th power 0.86-0.90 after the swap but 0.82-0.96 on steady days (forgets lessons seen once); newest-match-wins 1.00 everywhere, 3 seeds × 8 cells.

Odd: before adding path integration, a 30-day smoke run had exact recall at 0.675 of dark trips (the body drifted in the dark), so the walk got a path-integration scaffold; the smoke file was deleted, the number is kept here and in the README.

Lookup and reuse: L102 (link width 0.6 rad for ½x), L98 (the match as a ring part), L72 (the mean), L103 (averaged state fails: the reversal), L01 (the body limited recall before path integration), L50 (a chooser pays only when cases need different actions: here every cue needs its own place, fixed best 0.25). New lesson below.

Next: replace the scan-and-latch with schooled parts (a relay that carries a search outward and the shelf bit ring to latch on the first match); then the strip in a shelf creature (the reference bug) where the cue is a smell and the walk is its own.
