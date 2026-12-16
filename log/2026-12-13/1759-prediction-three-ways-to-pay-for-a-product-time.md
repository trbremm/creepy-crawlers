## 2026-12-13 17:59 — Prediction: three ways to pay for a product (time, ring mixer, plane)


Owner 17:54-17:58: "Multiplication doesn't work because it is a jump in time and our networks rely on finite causality speed", "An electric transformer does that", then "Do that. But I wonder if the imaginary plane could help. We are not physically bound like real electronics are." Built only from the compiler's geometric operations and shelf parts that need no torch; all three as boards run with `python -m volumes run`.

Lookup: L98 (arrow cells cannot make a·b in one cell; "use a twist or a sum form"), L146 (gates near rest). **Reused:** `volumes/boards/strip_glue.json` already multiplies in the plane: the shelf number-to-angle cell (nangle_avg3x_s2) turns g into an angle, the heading is twisted both ways by it and the twists are added by the shelf field adder (2 g v). I did not know this when I proposed the plane; it is the twist form L98 points to.

Designs, for a·b with a, b in [-1, 1]:
1. **Time** (b as a duration): for K·|b| ticks a switch lets a (or −a, by the sign of b) into an accumulator (plus with a one-tick delay loop); read out the accumulator / K. Pays K ticks, error from rounding |b| to 1/K.
2. **Ring mixer** (space plus duty cycle): b's sign flips a's sign through a switch (the four-diode ring), and |b| is a duty cycle of K ticks; averaging the switched signal over the K ticks gives a·b. Same cost as 1; it is design 1 written as a radio engineer would.
3. **Plane** (strip_glue as it is): b becomes an angle, a is twisted both ways and summed: one tick of geometry plus the learned angle cell's lag.

Predictions: 1 and 2 reach error ≤ 1/(2K) of |a| exactly (K = 8: ≤ 0.0625) after K ticks; 3 answers in 2 ticks with error set by the learned angle cell (I guess 0.02-0.05 rms). Between-worlds instrument: all three have align near 0 (a sign-flipping meeting, unlike every board measured at 17:21). If 3 has align near 1, it is not multiplying and I misread the board.
