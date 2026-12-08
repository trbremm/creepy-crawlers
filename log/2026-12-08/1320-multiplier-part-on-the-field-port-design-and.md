## 2026-12-08 13:20 — Multiplier part on the field port: design and predictions (before results)

**Owner (thread):** "A multiplication volume?" (after: would a sphere help the leg that cannot turn). The leg's turning needs the steer to
scale the stroke, a product of two inputs. Instead of a better leg, a general part: a **multiplier** cell.

**School (`JOB=mult python library/school.py`, 3 seeds, 3,000 steps).** Cell [F(a, 0), P, F(b, 0)], output = arrow x of the middle slice.
Target a·b one tick late (the port lag). a: half the rows a slow line (bug/cord.py), half a sine of period 12–28 ticks with slowly varying
amplitude (a swing); b: a slow line. Bar: RMSE ≤ 0.10 against the one-tick-late product (400-tick sequences); also reported for the corner
|a|, |b| > 0.8, where a sum of tanh units has most trouble making a product.

**Then:** leg = leg s2 (walks, hardly turns) with its swing output passed through a multiplier whose other input is a gain set from the steer
(the teacher's stroke factor 1 − 1.5 max(0, side·s)). This gain is computed by hand in the first test. If that turns, the gain itself is the next part.

**Predictions.**
- M1. 2 of 3 seeds meet the bar. The middle slice hears both field slices at distance about 1, and a product near the origin is easy, but the corners are not.
- M2. The corner error is at least twice the overall error in every seed.
- M3. Leg s2 + multiplier turns ≥ 70% of the teacher's at steer ±0.5 with straight walking kept (≥ 80%).
