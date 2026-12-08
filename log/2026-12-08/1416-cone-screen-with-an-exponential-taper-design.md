## 2026-12-08 14:16 — Cone screen with an exponential taper: design and predictions


**Ask (owner, 14:15 "yes"):** try a smoother taper, to see whether it fixes the reflection problem of the linear cone (cone results entry).

**Design.** `TAPER=exp python vision/cone_screen.py`: radius R = R0 TAU^(z/LZ), an exponential horn (the same fraction narrower per step,
so no sharp change of narrowing rate at the base). Same tip and base radii, rule, inputs and scores as the linear cone; cylinder control rerun.
Theory: a horn reflects little when its width changes slowly compared with the wavelength; an exponential horn passes waves above a cutoff.

**Predictions.**
- E1: the exponential cone gains more over its own base than the linear one with the same TAU (1.20 / 1.30 at TAU = 0.15).
- E2: still far below the ideal 1/TAU (< 2 at TAU = 0.15): the pulse is about as wide as the horn is long, so it is not a slow taper.
- E3: tip signal per input spot >= the linear cone's (10.6-13.6).
