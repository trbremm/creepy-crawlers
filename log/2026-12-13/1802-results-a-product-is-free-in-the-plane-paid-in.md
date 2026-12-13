## 2026-12-13 18:02 — Results: a product is free in the plane, paid in time elsewhere


Run: `python volumes/products.py --pairs 200 --json volumes/results/products.json` (output in `volumes/results/products.txt`; 26 s, standard library compiler, no torch). Boards: `volumes/products/{time,mixer,plane}.json` (new, geometry ops only, each with a second read-out through the shelf field adder fsum_L1H3_s1) and `volumes/boards/strip_glue.json` (as it is). 200 random pairs a, b in [-0.95, 0.95]; instrument on 120 of them (nudge a by 0.02 at tick 2).

| board | rms error of a·b | ticks to rms < 0.05 | align (instrument) |
|---|---|---|---|
| time, K = 4 / 8 / 16 | 0.043 / 0.020 / 0.010 | 3 / 6 / 11 | 0.07 / 0.09 / 0.09 |
| ring mixer, K = 4 / 8 / 16 | 0.088 / 0.044 / 0.021 (best tick) | never / 15 / 30 | 0.31 / 0.16 / 0.11 |
| plane, exact twists | 0.000 | 1 | 0.10 |
| plane with the shelf adder instead of plus | 0.084 at tick 8 | never | |
| strip_glue (learned angle cell + learned adder) | 0.082 raw; gain 0.75 (fitted on 100 pairs), 0.048 on the other 100 | 7 (after gain) | 0.19 |
| time / mixer with the shelf adder as accumulator | 0.13-0.27 | never | |

Calibration from 17:21: a true product has align 0.00, CD 1.00; every board measured then had align ≥ 0.92. All boards here have CD 0.96-1.00 and align 0.07-0.31: they multiply, in the instrument's sense too.

Against the 17:59 predictions:
- Time within 1/(2K): **held** (rms 0.020 at K = 8, after exactly K ticks; it is rounding of |b| to 1/K).
- Mixer "same as time": **wrong**. The leaky average carries ripple and lag; it needs about 2x K ticks for the error the count reaches in K (K = 8: 15 ticks to 0.044). The count resets per product; the mixer never resets, which is what lets it track a b that changes.
- Plane via strip_glue "2 ticks, 0.02-0.05": **wrong on time, right on size**. The learned angle cell and adder settle over 7-10 ticks and the cell's gain is 0.75, not 1 (after the gain, 0.048). The exact plane (a and b handed in as phases) answers in one tick with no error.
- Align near 0 for all: **held** (0.07-0.31, finite-sample; sum would be 1.00).

What it says: the product is not slow because of causality; it is slow because of the **code** the numbers travel in. As magnitudes, a·b needs b turned into something that can gate a (a count, a duty cycle), and that costs K ticks for 1/K precision. As phases, a·b is two twists and a sum (cos α cos β = ½[cos(α+β) + cos(α−β)]), local and immediate: the complex plane turns the product into adding angles. The cost moves to whoever makes the phase: the shelf's number-to-angle cell takes 7-10 ticks and loses a quarter of the gain. So the plane helps exactly where numbers already travel as phases (wave carriers, L97; RoPE twists, L102).

Odd: the shelf field adder cannot stand in for `plus` inside a one-tick loop (accumulator 0.2-0.27 off): a schooled stateless part follows its current input with a lag and leaks, so a loop through it is not a memory (key finding 9; memory needs its own part).

Next: a phase source that is not learned (a clock ring's phase, the wave relay's carrier) feeding the plane product; a product of a wave's phase with a slow want (the demodulator in water/twowant.py is a hand `times`; replace it with two twists).
