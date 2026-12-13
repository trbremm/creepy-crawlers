## 2026-12-13 12:20 — Can volumes do what tensors do: prediction

Owner's question (thread "Compare volumes with tensors", `RESEARCH:`): can volumes do what tensors do, and vice versa?

**Reading of "tensor".** In this repo "tensor" has two meanings, both checked: the `made_of: tensor` tag (PARTS.md, a plain tensor net with no spatial layout; owner 12-12: tensors are fine for compiling, wiring, bookkeeping and language, whatever senses, moves or grows stays a volume) and the compiled form (a volume frozen into a tensor schedule, `volumes/TENSOR_IR.md`). I use the first: fixed-index weight matrices, each unit with its own free weights, as in an ordinary MLP or RNN. The compiled form is the reduction "a volume at one draw is a sparse tensor", which is part of the answer.

**Lookup.** `python lookup.py tensor` found only the made_of tag and the BOLT tensor parts. Lessons that bear: L14 (tanh cells cannot make a product: flat multiplier 0/3, two-layer medulla 0/6), L15 (no ring school has picked one of several equal peaks), L25/L44 (below 1x a part acts like its sample), L52 (pinned sources give directions), SCHOOLS 4 (twist join multiplies, RMSE 0.02-0.03).

**Roles.** Research manager, treasurer and project specialist are this one session (disclosed). One blind domain adviser (fresh agent, no repo) gave an independent reading first. Its favourite explanation for L14 is a selection rule: inputs arrive as first-harmonic patterns (a cos θ, b cos θ), a·b lives in harmonics 0 and 2, a rotation-invariant kernel does not mix harmonics and the arrow port reads harmonic 1, so the product can reach the port only through a symmetry-breaking base. It predicted a·b·c (odd, cos³ holds harmonic 1) is easier than a·b. My own reading before seeing it was the same harmonic argument; we were not independent on this point.

**Treasurer (same agent).** The theory answers most of the question; spend compute only where it could change the answer: (E1) is L14 a law of the form or of the cells? (E2) is choosing blocked by locality or by the form? Keep each under 20 minutes of CPU, numpy only, no new shelf part.

### E1 design: products on a ring field (`tensorvol/product.py`)

Points at angles θ_i on a ring, n = 16·m. Two (or three) inputs arrive as arrows on the port, so each drives the ring as a first harmonic: z_i = a·(p1 cos θ_i + p2 sin θ_i) + b·(…) + base(θ_i); h_i = tanh(z_i); output = mean_i c(θ_i)·h_i (density-averaged). Settled, no recurrence (the question is the form of the read-out, not the dynamics). Trained with Adam, 3000 steps, batch 256, at a density drawn per batch from ½x to 3x (even ring, random phase, jitter 0.08 rad), 3 seeds. Tested at ½x, 1x, 2x, 3x, 8x on 20 draws each, even-jittered and uniform-random placements.

Arms (score: RMSE / std of the target, 1.0 = no better than guessing 0):
- **A** base constant, read-out first harmonic only (the port arrow). Prediction: a·b and a² **exactly unlearnable** (rel 1.00, a symmetry law: the map is odd in the inputs), a·b·c learnable (rel < 0.3).
- **B** base with harmonics 1-3, read-out first harmonic. Prediction: a·b learnable but weak (rel 0.1-0.4) and worse at ½x (the product rides on a small curvature).
- **C** base constant, read-out harmonics 0-2. Prediction: a·b learnable (rel < 0.1) and flat from ½x to 8x, because a low harmonic is integrated exactly by an even ring.
- **T** tensor: 16 free tanh units, mean read-out. Prediction: a·b rel < 0.05 at its own size; at "½x" (half the units kept at random) rel > 0.3 unless trained with random unit dropping (**Td**), which should hold ½x only roughly, since its units are samples with no smooth field to interpolate. "2x" for a tensor means jittered copies of its units.

What would change my mind: A learns a·b (the selection rule is wrong); C fails or degrades at ½x like T (the even-ring quadrature argument is wrong); Td holds ½x as well as C (resampling is not special to geometry).

### E2 design: choosing on a ring (`tensorvol/choose.py`)

Hand-set dynamics, no school (L15 says do not re-run a choosing school without a new ingredient; this asks which ingredient). A ring of n points (n = 64·m), K = 2-4 input bumps of equal width, one taller by a gap ε (1%-20%). Leaky tanh/relu field with local excitation (reach 0.15 rad) and inhibition. Arms: **L** inhibition is a local mean over reach R (0.3-1.0 rad); **G** inhibition is the mean over the whole ring (still a density-averaged quantity, one number); **T** tensor softmax/argmax control. Score: share of 200 trials that end with one bump and it is the taller one; settle steps; densities ½x-3x.
Prediction: G picks the taller bump for ε ≥ 2% at every density, settle time ∝ log(1/ε); L keeps several bumps whenever options are farther apart than R (≥ 2 winners), so choice needs a non-local summary; T exact by construction. Change my mind: L chooses with R well below the option spacing, or G fails at ½x.

## Result (12:50)

Runs: `python tensorvol/product.py` (arms A, B, C, T, Td × targets ab, abc, aa × seeds 1-3, 3000 steps), `ARMS=C2,C4 TARGETS=ab,aa TAG=_slices python tensorvol/product.py` (added after the first pass, see below), `python tensorvol/choose.py` (T, G, L0.3/1/2 × K 2-4 × gap 0-20% × ½x-3x, 200 trials per cell, jitter 0.02 rad), `JIT=0 ARMS=G TAG=_even python tensorvol/choose.py`. Tables: [tensorvol/results/summary.md](../../tensorvol/results/summary.md); write-up: [tensorvol/README.md](../../tensorvol/README.md). About 2 minutes of CPU for products, 6 for choosing. Hand gradients checked against finite differences (one bug, a factor of the slice count in the multi-slice gradient, found and fixed before the reported runs; Adam is scale-free, so results were unchanged and the rerun matched to the digit).

**Products, against the predictions** (miss = RMSE / spread of a·b, median of 3 seeds, 20 draws, even rings):
- A (arrow port): 1.00 at every density and every seed for a·b, and no fit to a² either. **As predicted**, a symmetry law.
- B (lopsided base): 0.60-0.74. As predicted, weak.
- C (read-out harmonics 0-2): 0.25 at ½x to 0.14 at 8x. **Prediction (< 0.1, flat) failed**: one ring gives one radial curve, which cannot match r² over the whole input range. Added C2 and C4 (2 or 4 slices on the same port): C4 0.05 at ½x, 0.02 at 8x, 3/3 seeds.
- T: 0.01 at its own size, 1.57 with half its units, 0.02-0.04 with jittered copies. Td (schooled dropping units): 0.55 at ½x but 0.32 at full size. **As predicted**: dropout buys some ½x at a large cost.
- Scattered (not even) points at ½x: C4 0.30, like Td. So even placement makes density a quadrature, random placement makes it a sample.
- a·b·c (odd, allowed by the law): 0.74-0.93 for A, B, C. The adviser's "easier than a·b" holds only barely.

**Choosing, against the predictions:**
- L (local, reach 0.3-2 rad): two or more options on in ≥ 97% of 28,800 trials. **As predicted.**
- G (ring-wide mean), jittered: right 0.36-0.69 at 2%, 0.70-0.89 at 5%, 0.98-1.00 at 20% (1x-3x). **Prediction (G right for gaps ≥ 2% at every density) failed.**
- Why: a diagnostic (K = 3, gap 5%, 100 trials each) removed noise or jitter separately. Without noise: unchanged (70 right at 1x). Without jitter: 100/100 at 1x and 3x. The sample, not the noise, decides near-ties. Rerun on exactly even rings: G 1.00 at a 2% gap at 2x-3x (the tensor: 0.69-0.88), and at ½x three options fail (0.36-0.51 for 2-5%) while two and four (which sit on the same grid of 32 points) pass at 5%.
- T (K units, all-to-all): 0.69-0.88 at 2%, 0.99-1.00 at 5%.

**What changed in my mind.** L14 was too broad: products fail at the arrow port by symmetry, and the cure is a read-out of the second ripple plus a few slices, or a twist. L15's missing ingredient for choosing is plausibly a ring-wide mean on an evenly placed ring; and a mixed-density school with jittered points may be asking the part to choose against the sample. Neither is shown inside a shelf part yet.

**Lookup and reuse.** L14 (reframed by L71), L15 (L72 names the ingredient), L25/L44 (½x as a sample: choice at ½x shows the same), L08 (lag per join: the cost of non-local wiring), SCHOOLS 4 (the twist is a product by rotation; same law). Nothing on the shelf was retrained.

**Odd or suspicious.** Arm A schooled itself to a large base (b = 2.35) and near-zero gains, i.e. it learned to answer 0, the best an odd map can do on an even target. The C4 page plot can show 0.01-0.02 on one draw where the 20-draw median is 0.05 at ½x. The chooser parameters were set by hand on a few trials of G and T at K = 3 and gap 5% (selected there, tested on the full grid).

**Next.** Test the law on the shelf: give the vision medulla (PR 274) a second-ripple read-out and see whether delay × neighbour becomes learnable; school a chooser with a ring-wide mean channel at even placement against one with jitter. Both submitted to the pool as leads.
