## 2026-12-08 09:55 — Gait chain: the timing error depends on the wave period (dispersion), and is regular across boards


Follows LOG 2026-12-08 09:50. Owner asked whether moiré can help with the timing error. First I checked whether the error is regular.

**Run.** `python ribbon/gait_lag.py` (new; copied from a /tmp script). It uses 6 random 96-segment boards of round-3 sandwich parts with plain 2-slice reference ports (the same picks as rboards, rng 5). Each board runs at fixed periods 12, 18 and 24 ticks, 32 sequences each. For every slice it fits the phase and turns it into ticks late against the design, then splits that delay into the part (6 slices) and the port (the gap between pieces). Output: `ribbon/results/gait_lag_l1n24.txt`.

**Numbers (ticks late at the 96-segment tail, 6 boards).**
- Period 12: +4.5 to +6.3.
- Period 18: +1.5 to +3.8.
- Period 24: −2.1 to +2.1.
- Delay inside each part (6 slices): +0.07 to +0.20 ticks, about the same at every period.
- Delay per port: about +0.2 at period 12, about 0 at 18, and −0.1 to −0.3 at 24. Its spread between ports is large (sd 0.1–0.6).

**Reading.**
- The error is not a random walk. It has the same sign and about the same size on every board at a given period.
- It depends on the period: the chain is **dispersive**, carrying fast waves more slowly than slow ones. The ports are where most of this period dependence comes from.
- So the timing error is a smooth, regular slip between the body's wave and the designed wave: a beat along the body. This is the kind of regular pattern that can be measured and compensated, rather than noise.
