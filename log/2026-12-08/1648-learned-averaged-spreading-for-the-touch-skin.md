## 2026-12-08 16:48 — Learned averaged spreading for the touch skin, in place of the hand-written heat kernel: design and predictions



**Owner** ("yes", 16:48, to "test a learned, averaged spreading in place of the hand-written part"). Background: the drum skin (LOG 15:13) spreads the touch with a hand-written heat kernel and normalises it by the total pressed length. My answer in the thread (15:16) called the spread fair (the 10 cm width is the port's own convention), the normalisation less clean (a sum over the whole skin), and proposed this test under the new averaging rule (CLAUDE.md, finding 11).

**Design (`walk/tentskin_avg.py`, new):**
- **Local cell:** as the drum skin (own 8 pressure points at the end of the press → q ≥ 0, side; f(0) subtracted), trained jointly here.
- **Spreading ribbon (learned):** 4 numbers per skin cell, 30 ticks, h ← ½ h + ½ tanh(A h + (S/S0) Σ_j W(d_ij) h_j + U src + b), src = (q, q·side). W(d) is a 4 × 4 learned function of the distance in metres (4 bumps at 0–6 cm, reach 6 cm). The factor S/S0 divides the neighbour sum by the density (cells per metre / 40), so a cell hears a mean. Read-out field_x = v·h. No normalisation is given; the tanh must learn it. 113 numbers in the ribbon, 291 in all.
- **School (rule 11):** each batch a new density, ½× to 3× of 2.5 cm (S = 0.83–5 cm), cell places jittered by 5% of S. 16 touches per batch, 1,500 batches, 3 seeds. Only the last tick of the press is used, as in the drum skin.
- **Control:** NORM=0, links summed (no S/S0), the same mixed-density school, 3 seeds.
- **Tests:** skin alone at 0.83 / 1.25 / 2.5 / 5 / 8 cm, regular and jittered places (200 touches each). Arm boards with the plain-arrow ES bend cells (300 touches) on 16 and 24 segments at 1.25 / 2.5 / 5 / 8 cm (8 cm is outside the trained band); the summed control at 1.25 and 5 cm.

**Predictions** (written after training, about 2 min per seed, before any test):
- **L1.** On 16 and 24 segments, at 1.25, 2.5 and 5 cm, the averaged skin is within 5 points of the hand-written drum skin (LOG 15:13) in 2 of 3 seeds.
- **L2.** At 8 cm (outside the trained band) within 10 points of its own 2.5 cm score, 2 of 3.
- **L3.** False arrows away from the touch ≤ 0.02 at every spacing in the band.
- **L4 (control).** The summed links trained at mixed density do worse: ≥ 10 points under the averaged ribbon at 1.25 or 5 cm in 2 of 3 seeds. Risk: a 4-number tanh ribbon can learn the density itself from how loud its neighbours are, so the sum may also cope.
