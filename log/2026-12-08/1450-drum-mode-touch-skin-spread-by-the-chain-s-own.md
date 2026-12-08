## 2026-12-08 14:50 — Drum-mode touch skin: spread by the chain's own heat kernel (eigen decomposition), trained cell only local; design and predictions



**Owner** (thread, 14:49): "can we use any of our recent strategies, multiplication, eigen decomposition, etc. To scale that to size?" (the touch skin of LOG 14:44, which failed at spacings it was not trained at).

**Diagnosis (LOG 14:44).** The learned skin spreads the touch with learned neighbour messages. A hop is 1.25 cm in one skin and 5 cm in another, so the learned "10 cm" spreads to the wrong distance and leaves false touches.

**Design (`walk/tentskin_drum.py`, new): let the shape do the spreading (as the seams, the twist join and the trees' drum mode).**
- **Local cell (trained):** sees only its own 8 pressure points at the end of the press and says (q ≥ 0, side). No messages, no spacing input. f(0) is subtracted, so an untouched cell says exactly 0. 8 → 16 → 2, 178 numbers.
- **Spread (by the shape, hand-written):** the skin chain's metric Laplacian (links 1/s², reflecting ends) is eigen-decomposed, and the source q·side·s is spread by its heat kernel V diag(exp(t λ)) Vᵀ with t = W²/2. That makes a 0.1 m wide spot in metres at any spacing. It is normalised by the pressed length M = Σ q s, the weight on the constant eigenvector (λ = 0), times √(2π) W. Check with a point source: peak 1.00 / 1.01 / 1.04 / 1.12 at 1.25 / 2.5 / 5 / 8 cm (8 cm is coarse for a 10 cm spot).
- **Trained at one spacing only (2.5 cm),** by gradient through the fixed spread, against the designed field. 1,500 touches, 2,000 steps, 3 seeds. Training took 13 s per seed (final loss 0.0028; the learned skin ended at 0.003–0.007).
- **Boards:** as LOG 14:44. Fine-tuned bend cells, 300 touches, spacings 1.25 / 2.5 / 5 / 8 cm on 16 and 24 segments, 2.5 cm on 8 and 12, 24 late.
- **What is hand-written now:** the spread and the normalisation (a fixed kernel set by geometry, like the port slice). Nothing learned depends on spacing.

**Predictions** (written after the 13 s training, before any quality or board numbers):
- **D1 (scales).** On 16 and 24 segments, at 1.25, 5 and 8 cm, each drum skin is within 5 points of its own 2.5 cm score, 3 of 3 seeds. 8 cm is the risk (20 cells; the kernel overshoots 12%).
- **D2 (no false touches).** Mean |arrow| far from the touch ≤ 0.02 at every spacing (learned skin: 0.01 at 2.5 cm, up to 0.10 at 1.25 cm).
- **D3 (as good where trained).** At 2.5 cm within 5 points of the learned skin (16: 86 / 86 / 85; 24: 82 / 74 / 63, by receiver).
- **D4 (risk).** Wide or long objects make a wider spot than designed (the spread is of the whole pressed stretch, not its centre). If that costs, it shows on 24 segments first.
