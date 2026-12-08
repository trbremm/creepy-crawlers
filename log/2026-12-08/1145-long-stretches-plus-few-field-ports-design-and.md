## 2026-12-08 11:45 — Long stretches plus few field ports: design and predictions (before running)


**Owner (thread):** "What if we plug extrapolators between parts?", then "We improved the extrapolators". These are the size extrapolators: loops and ribbons trained at 8 bits that run at 128, LOG 12-06 and 12-07. Then "Yes" to this test.

**Idea.** Remove joins instead of improving them. A long run of one kind should be one part that simply runs longer, with no ports inside it. Field ports go only where different parts meet. Then the number of joins grows with the number of kinds, not with the length.

**Today's field parts are not size extrapolators.**
- `dip` parts (LOG 10:19) were trained on 12 slices. Alone at 96 they fade: 0.26–0.94 strict.
- They hold 96 only with a port every 6 slices.
- The gait pilots (LOG 06:15) showed that training on longer chains is the cheapest cure: trained on 12 rather than 6 slices, the 96-slice share went from 0.28 to 1.00.

**Design.**
- `ribbon/fieldport.py`, with `NSEG` and the new `MAXPORTS` and `TAG` taken from the environment.
- Train `dip` parts with `NSEG=24 MAXPORTS=1 TAG=_n24`: 24-slice chains, with 0 or 1 field port per batch. 3 seeds × 2 jobs, 4,000 steps.
- New command `long`: 96-segment bodies, 20 per layout, each made of pieces drawn at random from the learned parts (at least 2 different parts), joined through field ports:
  - 2 × 48 (1 port);
  - 3 × 32 (2 ports);
  - 4 × 24 (3 ports);
  - 16 × 6 (15 ports, as in 10:19).
- The same layouts are also run with the 12-slice parts from 10:19.
- Strict and phase-free scores as before.

**Predictions.**
- L1. At least 4 of 6 `_n24` parts learn, and at least 3 of those follow alone at 96 (strict share ≥ 0.9).
- L2. With `_n24` parts, 3 × 32 bodies are followed exactly (strict) in at least 12 of 20, against 8 of 20 for 16 × 6 pieces of 12-slice parts (10:19).
- L3. With the 12-slice parts, fewer and longer pieces are worse than 16 × 6, because those parts cannot carry 32 slices alone.
- L4. Phase-free at 96, 3 × 32 with `_n24` parts: at least 17 of 20, at least as good as 16 × 6 today.
