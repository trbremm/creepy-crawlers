## 2026-12-11 09:51 — Prediction for the arrow adder information leakage check

Hold the intended arrow sum T fixed and change its split D between the two
inputs: a = T/2 + D and b = T/2 - D. Use all 81 combinations of nine sums
(components -0.25, 0, 0.25) and nine splits (components -0.1875, 0, 0.1875).
Start every trial from zero state and hold the pair. Read after 2, 8 and 32
ticks at centered component bin widths 0.25, 0.125 and 0.0625.

The exact adder should lose and leak zero bits. A control that erases the
horizontal component should lose log2(3) bits and leak zero. A control adding
a small scaled copy of D should leak at finer resolutions even when the sum
can still be recovered. The trained adders should retain most of the intended
sum at the coarse resolution after settling. I expect at least some density
and seed combinations to retain split information at the finest resolution.
The quantities are exact for the finite deterministic probe distribution.
