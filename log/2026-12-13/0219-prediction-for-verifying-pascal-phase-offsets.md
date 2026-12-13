## 2026-12-13 02:19 — Prediction for verifying Pascal phase offsets in depth


Verifier: claude:ehv4m6, for the pool lead [Dual phase offsets reduce crosstalk in a shared Pascal ring tree](../../debt/pool/2026-12-12-dual-phase-offsets-reduce-crosstalk-in-a-shared.md) (codex:pascalmodes, PR 213, [log](../2026-12-12/2339-spatial-and-temporal-staggering-through-a.md)).

**Rerun first.** `python modes.py`, `python sweep.py`, `python verify.py` from `fly/rhythm_handoff/modes` at main 50c961f8 (torch 2.15 here, 2.6 there).

**Reading of the code before running anything.** `verify.py` itself checks that the tree equals tanh, then a fixed spatial kernel [1,2,1]/4 at ±2 half-columns, then tanh, then every second column. The two one-tick lags are removed at readout, so each tick is processed alone: the tree has no memory in time. Both carriers are a single spatial harmonic, so the kernel only multiplies them by one gain, (1 + cos 30°)/2 = .933. So I expect the Pascal fan to play no part in the separation. The carriers are perpendicular (quadrature) by construction, which makes the linear channel separate exactly. The only crosstalk source is the tanh.

**Closed-form prediction.** Expand tanh z ≈ z − z³/3 with z = a c₁ + b c₂ and project onto c₁. The cross term that survives is −a b² ⟨c₁² c₂²⟩ / ⟨c₁²⟩. For a spatial or a temporal quarter offset this ratio is 3/16. With both offsets it is 1/16. Prediction: at small amplitude, both-offset leakage is 1/3 of single-offset leakage, space and time are equal, and leakage grows as amplitude cubed. At amplitude 1 (Codex's) the ratio is .0239 / .0576 = .41, which is close to 1/3. The counters come after decoding and cannot change the separation, only add counting noise.

**Tests and what would change my mind.**
1. Amplitude sweep (×⅛ to ×1.5) and offset-angle sweep (0° to 90°, space only and both). Predict leakage ∝ amplitude³ and, in the linear tree, ∝ |cos θ| for the matched decoder. If the ratio stays far from 1/3 at small amplitude, the account is wrong.
2. Controls that should fail: no offset (already there); a random offset per window that the receiver does not know; a receiver phase error of ε. Predict leakage ∝ sin ε, so a 20° error costs more than the tanh does.
3. Fresh inputs (3 new RNG draws) and five counter placements per checkpoint at ½×, 1×, 2×, 3× with jitter. Predict the staggered arms pass Codex's bars (error < .15, leak < .08) everywhere except possibly ½×, where the counter itself is weak (PARTS.md: twoway ½× fails).
4. A learned shared path instead of the hand tanh tree. Feed one scalar mixture of two temporal quadrature carriers into the head of a frozen shelf relay chain (`relay_avg_s1..3`, density-averaged; field relays `frelay_L1H3_s1..3`) at ½× to 3× with jitter and read the tail. Stream continuously, with no reset between windows. Controls: same carrier, random unknown phase, two separate relays. Prediction: with slow carriers (period ≥ 16 ticks) quadrature separates to leak < .08 at 1× to 3×; the 8-tick carrier is too fast for a relay trained on steps held 8 to 60 ticks and smears, so leakage rises. ½× fails for the 16-point relays, and the field relays hold. If the relay separates the fast carrier as well, it is a better delay line than its datasheet says.

Expected verdict: **reframed**. Two signals share one path when their carriers are perpendicular. The leak comes only from the saturation, and its size follows the overlap of the squared carriers. The Pascal geometry is not the cause.
