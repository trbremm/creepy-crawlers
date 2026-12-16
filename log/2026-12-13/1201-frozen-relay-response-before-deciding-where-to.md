## 2026-12-13 12:01 — Frozen relay response before deciding where to grow

#34 scout. L46 says to recalibrate before growing. Check the shelf relay_avg_s3
on a three-sign pulse sequence followed by quiet. Expect lags one, two and
three on the reference board. A smeared response would change the design.
Observed shelf outputs change sign at lags 1, 2 and 3. On drives .65,
-.55, .8 then silence the first output at tick 4 was -.0196 and the last
was -.2591. Residual activity motivates a ternary dead zone.
