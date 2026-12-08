## 2026-12-08 10:05 — Field port: a port language set by geometry, not learned (design and predictions, before running)


**Owner (thread):** "I keep thinking about the volumes having different languages". I offered three ways forward: one lingua franca (what the sandwich does), translators, or a language nobody has to learn. The owner chose the third.

**The problem in those terms.**
- Round 2 (LOG 07:20): each part wrote the port's unlabelled 15 numbers in its own way, so pairs failed.
- Round 3 (sandwich) worked by making every part learn one frozen reference's code.
- The restorer (LOG 09:50) spoke the reference's code but not the parts' version of it.
- In all three, the meaning of the port's code was **learned**: by the reference, by each part, or both.

**Idea: the code is a pattern in space.** A slice is a ring of 16 points around the axis, and every point has a place (radius r, angle θ). A slice's *field* is its dipole: m = (2/16) Σ_k h_k (cos θ_k, sin θ_k). That is where on the ring the activity sits, an arrow across the slice. The arrow is computed from the points' places, with no trained read-out weights, so every part has the same "words" whatever its seed or job, and however its points are arranged.

**New `ribbon/fieldport.py`.**
- **Parts** are as in board.py and gait.py (16 points per slice, one slice repeated, places and listener curves learned). But the learned read-out (`ro`, `c`) and the learned clock-input gain are **not used**. A part's output at each slice is that slice's field. Its input is whatever it hears.
- **Field slices are not trained.** They hold 16 points at fixed, even angles (r 0.6, z 0.5). Their states are set each tick: h_k = m_x cos θ_k + m_y sin θ_k. Two kinds:
  - the **clock** slice before the head, which writes the clock's wave;
  - the **port** slice between two parts, which writes the field that the slice before it had one tick earlier. A port is one slice thick and counts as one slice of lag.
- **Two codes:**
  - `rot`: the arrow rotates, m = (sin φ, cos φ). It carries the wave's phase directly.
  - `dip`: the arrow only swings along x, m = (sin φ, 0).
- **Jobs:** `body` (pass the wave on, lag 1) and `invert` (the same, turned over).
- **Training (sine, LAG 1, 12 slices, 4,000 steps, noise 0.05):**
  - 0 to 3 field ports at random inner places in each batch. This is allowed because the port is fixed geometry, not a trained reference.
  - The loss is on every part slice's field against the design (both components for `rot`, x only for `dip`).
  - 3 seeds × 2 jobs × 2 codes = 12 parts. No reference anywhere.
- **Tests:**
  - alone at 24 and 96 slices;
  - a pair table of 6 + 6 slices for every ordered pair across seeds and jobs, joined through a field port;
  - 20 random boards of 6-slice pieces per length (24, 96) through field ports, and the same boards joined directly (no port);
  - the strict score and the phase-free score as in LOG 09:41, on the x component.
- **Compared with:** round 1–2 parts with learned read-outs, joined through the reference port (0 of 20 boards at 24), and round 3 sandwich parts (4 of 20 strict, 14 of 20 phase-free at 24; median phase-free share 0.81 at 96).

**Predictions.**
- F1. At least 5 of 6 parts learn in each code (all 12 training slices within RMSE 0.25).
- F2. Pairs through a field port: at least 90% of the pairs that are made of learned parts join (phase-free 1.00), across seeds and jobs, in at least one code. This is the main claim: a shared language without a shared teacher.
- F3. At 24 segments, boards through field ports in the better code reach phase-free in at least 14 of 20, at least as good as the sandwich parts.
- F4. `rot` beats `dip` on timing: a smaller tail phase lag at 96, because the phase is written in the code rather than inferred from a swinging value.
- F5. Joined directly with no port, boards are clearly worse: parts' interiors cross-talk, as everywhere before.

**Risks:**
- The field is relative to the shared x axis. A part turned about the axis would speak a turned dialect. Here every part sits in the same frame, so this is not tested.
- A part may learn to write the field but read something else from the port, such as a few points near its own place. That should show as failed pairs.
