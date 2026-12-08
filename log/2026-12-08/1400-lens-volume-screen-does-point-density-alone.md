## 2026-12-08 14:00 — Lens volume screen: does point density alone make a Luneburg lens? Design and predictions


**Ask (owner, 13:50):** "If a sphere concentrates a dot, can't we make lens volumes?" (and "Cones?", next).

**Design (`vision/lens_screen.py`, no training, as the sphere screen).** A disc of points of radius R; local spacing S0 / n(r).
- **Lens:** n(r) = sqrt(2 - (r/R)^2), the Luneburg profile (denser toward the centre).
- **Control:** even spacing (n = 1).
- **One rule everywhere, with no position term:** "move toward your neighbours' average", neighbours weighted by a Gaussian whose width is
  0.6 local spacings (u'' = C * (weighted mean of neighbours - u) - damping u'). Counting neighbours in local spacings makes the wave speed
  proportional to the local spacing, so where the points are denser the wave is slower. Point density alone plays the refractive index.
- **Input:** a flat wave from direction theta, entered through the rim (each rim point facing the wave gets a short pulse when the flat front
  reaches it). **Output:** the strongest |u| on each far-half rim point. Score: error of the brightest far-rim point from theta + pi
  (median of 24 directions), focus share within +-20 deg, peak / far-rim mean. R = 3, 4, 6, 8 (S0 = 0.5).
- **Disclosed:** one debug look before writing this, at R = 3 and 2 directions: lens 2.9 deg (contrast 1.38), even 25 deg (1.03).

**Predictions.**
- L1: the lens focuses within 10 deg at every R; the even disc does not (median error > 20 deg).
- L2: the lens's peak contrast grows with R (more points per wavelength).
- L3: lens focus share >= 0.5 at R >= 6.

**Why it matters for the eye.** A lens turns the *direction* of an incoming wave into *where* a spot sits, by shape alone. If it holds, a
lens volume can stand in front of the eye ring as its optics (raw waves in, a spot on the rim out), and the field port's arrow reads the
spot. Limit known in advance: a lens images every source, so two lights give two spots; a chooser is still needed after it.
