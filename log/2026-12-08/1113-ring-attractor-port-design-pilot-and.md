## 2026-12-08 11:13 — Ring-attractor port: design, pilot and predictions (before training)


**Owner (thread):** "I do like the elegance of solving it with topology", then "Do it" on the ring-attractor port I proposed.

**Idea.** The arrow on a ring is the lowest mode a circle can carry: an angle on S¹. A ring of points coupled by a cosine of their angular distance (near points excite, opposite points inhibit) settles into one bump, a ring attractor. Only the bump's angle is free, and its height is set by the ring itself. So the ring should:
- **insulate**: only the angle passes;
- **restore**: the height is rebuilt at every join;

with a fixed coupling, untrained and the same for every port, instead of the hand-written read-and-write.

**Design (`ribbon/fieldport.py`, `PORT=ring`).**
- The port slice has 16 fixed points at even angles (r 0.6).
- Update: h ← ½h + ½ tanh(RJ · (2/16) Σ_l cos(θ_k − θ_l) h_l + RG · Σ_j Kp_kj h_j).
- Kp is the passive kernel from LOG 10:28: each point hears the points behind it, exp(−(d/0.5)²), rows normalized.
- `rot` code only. A ring holds a fixed-length arrow that turns, which is exactly the `rot` code. The `dip` arrow changes length through zero, which a ring cannot carry, so it would come out as a flipping square wave.
- Parts are retrained with the ring port in their chains: `body` / `invert`, 3 seeds, 4,000 steps, 0–3 ports per chain. Names end `_ring`. Boards and pairs are as in 10:05.

**Pilot (`/tmp` script, ring alone, driven by a clean rotating arrow through the same kernel; 200 ticks, the last 100 measured).** Grid: RJ 1.05–3.0, RG 0.5–4.0, period 12 / 18 / 24, input amplitude 0.3 / 1.0.
- A stiff ring (RJ ≥ 1.35) with weak input (RG ≤ 1–2) does not follow. The bump stays pinned to the 16 points, and its phase against the input is uniform (sd about 100°).
- **Chosen: RJ 1.2, RG 4.0.** At input amplitude 1.0 it follows locked (sd 0°), with output amplitude 0.99–1.17 and a delay of 1.4–1.75 ticks (1 tick is designed). At input 0.3 the amplitude is restored to 0.72–1.02, but the delay grows to 2.4–3.5 ticks: **a weak input arrives later**.
- In the chain: a part trained for the hand-written port (`field_rot_body_s2`), with 6 + 6 slices through one ring port and no retraining: phase-free 1.00, tail amplitude 1.02, but 36° late (strict 0.50). *(Corrected: this line first gave 0.93 and 43°. That number came from a bug: the first code version ran the passive port under the name `ring`.)*

**Predictions.**
- G1. At least 4 of 6 parts learn.
- G2. At least 16 of 20 pairs join (phase-free).
- G3. Amplitude holds at 96 segments: tail amplitude ≥ 0.8, better than the passive port (0.18).
- G4. Timing is the weak point. The 96-segment tail lags by more than the hand-written port (dip +3°, rot −19°), unless the parts learn to pay the ring's delay back. Strict whole-body success at 96: ≤ 5 of 20.
- G5. Phase-free at 24 segments: at least 15 of 20 bodies.

**Bug found before any result was used.** The first training round (6 parts) ran the passive port under the name `ring`: an edit replaced the passive update line instead of adding the ring line. I noticed because every number matched the `_passive` rot parts exactly, including the training history. Those outputs were deleted, the code was fixed, and the parts are retrained below.
