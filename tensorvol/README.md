# Can volumes do what tensors do, and vice versa?

(The owner meant transformers; the tensor answer stays because it carries the transformer one. [Jump to transformers](#transformers).)

Owner's question, 2026-12-13 (`RESEARCH:`). Log: [2026-12-13 12:20](../log/2026-12-13/1220-can-volumes-do-what-tensors-do-prediction.md). Toy: [docs/volume/tensors.html](../docs/volume/tensors.html).

**"Tensor"** here means what the `made_of: tensor` tag means in [PARTS.md](../PARTS.md): fixed-index weight matrices, each unit with its own free weights, no spatial layout. **"Volume"** means a part on this shelf: points in space, one shared link rule of distance and direction, links divided by point density (a mean), base and read-out as smooth fields, schooled at mixed density.

## The answer in four lines

1. **Volume to tensor: always, exactly.** Freeze one draw of points and a volume is a sparse recurrent tensor, `W_ij = k(p_i, p_j) / m` for neighbours, zero elsewhere. The compiler does exactly this (strip kernel, replays < 1e-12; `volumes/TENSOR_IR.md`). Nothing a volume does at one draw is beyond a tensor.
2. **Tensor to volume: only with help.** Any table can be written as a function of positions, but that is a lookup, not a rule. Under the volume's real limits (one smooth shared rule, short reach, low dimension) a plain volume is a convolution. Three things buy back generality: lopsided fields (a base or read-out that varies with place), time (one reach per tick; L08), and a summary that reaches everywhere (a ring-wide mean, or the board's ports, which are the tensor layer between parts).
3. **What only the volume has: a rule for making more of itself.** It can run at ½x to 8x density, on a bigger body, with other points, because its weights are a function of place. A tensor has no place to put a new unit. This is what the measurements below show, and it costs precision and freedom.
4. **What the tensor has that a volume pays for: freedom per unit.** Arbitrary wiring, any pattern however fine, any product through any unit. A volume gets products and choices from geometry (a twist, a second ripple, a ring-wide mean), and fine patterns only above its sampling limit.

In the project's terms: a tensor is a volume whose geometry has been thrown away; a volume is a tensor with a rule for making more of itself.

## Measured (this folder)

Small purpose-built rings, not shelf parts. Numpy only. `python tensorvol/product.py`, `ARMS=C2,C4 TARGETS=ab,aa TAG=_slices python tensorvol/product.py`, `python tensorvol/choose.py`, `JIT=0 ARMS=G TAG=_even python tensorvol/choose.py`, then `python tensorvol/summary.py` ([results/summary.md](results/summary.md)).

**Products** (`product.py`). Inputs reach a ring through the arrow port, so each is a first ripple (harmonic 1) round the ring. Miss = RMSE / spread of a·b (1.00 = no better than answering 0). Median of 3 seeds, 20 point draws per density, even rings with 0.08 rad jitter.

| arm | weights | ½x | 1x | 2x | 8x | scattered ½x |
|---|---|---|---|---|---|---|
| A ring, base round, read-out harmonic 1 (the arrow port) | 7 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| B ring, base harmonics 0-3, read-out harmonic 1 | 13 | 0.74 | 0.64 | 0.64 | 0.60 | 1.64 |
| C ring, base round, read-out harmonics 0-2 | 10 | 0.25 | 0.20 | 0.17 | 0.14 | 1.57 |
| C4 four ring slices on one port, read-out 0-2 | 40 | **0.05** | 0.05 | 0.03 | **0.02** | 0.30 |
| T tensor, 16 free tanh units | 64 | **1.57** | **0.01** | 0.04 | 0.02 | |
| Td tensor schooled dropping units (50-100%) | 64 | 0.55 | 0.32 | 0.32 | 0.32 | |

- **A symmetry law, not a schooling failure.** With a round base, the arrow-port ring's map is odd in its inputs, and a·b and a² are even, so the port cannot carry them: 1.00 on every seed and density. A lopsided base lets a little through (B). Reading the second ripple (C) does it; several slices give several radial curves and it becomes precise (C4). This refines L14: the flat multiplier failed at the port, not because tanh cells cannot multiply. The twist join (SCHOOLS 4) works for the same reason: turning an arrow is itself a product.
- **Even rings are quadrature, scattered points are dropout.** An even ring averages a smooth field almost exactly, so C4 loses little at ½x. Scattered points are a random sample, and the ring at ½x (0.30) behaves like the tensor schooled with dropout (0.55). A tensor at ½x without that school is lost (1.57); with it, it pays 30x in precision at full size.
- **a·b·c** (odd) is not blocked by the law but barely learned by A, B or C (0.74-0.93). The blind adviser predicted it would be easier than a·b; only marginally.
- Two of three seeds of C and B never found a² (stuck at 1.00); C2 and C4 found it on all three.

**Choosing** (`choose.py`). Hand-set field, no school. K = 2-4 bumps evenly round a ring of 64m points, one taller by a gap; 400 settling ticks; 200 trials per cell. Right = exactly one bump on and it is the taller.

| inhibition | gap 2% | gap 5% | gap 20% |
|---|---|---|---|
| local mean, reach 0.3-2 rad | several stay on in ≥ 97% of 28,800 trials, every K, gap and density | | |
| ring-wide mean, points jittered 0.02 rad, 1x-3x | 0.36-0.69 | 0.70-0.89 | 0.98-1.00 |
| ring-wide mean, exactly even ring, 2x-3x | **1.00** | 1.00 | 1.00 |
| ring-wide mean, exactly even ring, ½x, K = 3 | 0.36 | 0.51 | 0.95 |
| tensor, K units, all-to-all inhibition | 0.69-0.88 | 0.99-1.00 | 1.00 |

- **Choice needs a summary that reaches every option.** Local inhibition leaves one winner per reach, so options farther apart than the reach all stay on (Amari's neural fields). A ring-wide mean is one number and is still a mean, so it does not change with density; it is the volume's version of the tensor's all-to-all inhibition.
- **Near-ties are decided by the sample, not by noise.** Removing the noise did not change the misses; removing the 0.02 rad jitter removed them all at 1x and 3x (100/100 right, gap 5%, K = 3). On an even ring at 2x-3x the field averages its noise over many points and beats the tensor at a 2% gap. At ½x, three options do not sit on the same grid of 32 points and the sample picks (two and four options, which divide 32, still pass at a 5% gap: 1.00 and 0.99).
- This does not show that a school can learn to choose. It names the ingredients L15 asked for: a ring-wide mean and even placement; and a reason a mixed-density school might punish every choice (each draw favours a different option).

## Inferred, not measured here

- **Arbitrary non-local wiring.** A volume reaches distance D in about D / reach ticks, and each tick averages, blurring fine detail (L08: one tick of lag per join). Expander-like wiring does not embed in low dimension. The project already answers this by composing: a board is a tensor of volumes, ports carry the long links.
- **Fine patterns at low point counts.** A ring pattern finer than half the point spacing aliases. This is the sampling limit behind "the fineness of the ring pattern predicts loss at half density" (PR 293) and behind ½x three-option choice above.
- **Motion detection** (PR 274, a signal times its delayed neighbour) is a product of two arrows from different times. By the law above, a cell that hears and speaks only first ripples cannot carry it; a second-ripple read-out or a twist could. Untested on the medulla itself.

## What each form explains (for the cognition question)

A volume says *what the rule is* wherever you look: you can cut it, resample it, grow it, and see its pattern as shape. A tensor says *which connections exist*: precise, arbitrary, with no idea how to make one more. The volume's failures are lawful and visible (a symmetry it cannot break, a sample too coarse for its pattern, a choice that needs a summary nobody local holds), which is the legibility the project is after.

## Advisers

One blind domain adviser (a fresh agent with no repository access) answered first. It favoured the same harmonic selection rule for the multiplier and predicted: round base fails, harmonic base or even nonlinearity helps (confirmed: B weak, C works); a·b·c easier than a·b (barely); for choice, a hand-set field with long-range inhibition works and the arrow-MSE objective may punish choices (not tested). Research manager, treasurer and project specialist were one session.

<a id="transformers"></a>
## Transformers (the question the owner meant, 2026-12-13 12:22)

Log: [2026-12-13 13:24](../log/2026-12-13/1324-can-volumes-do-what-transformers-do-prediction.md). Toy: [docs/volume/transformers.html](../docs/volume/transformers.html).

### The answer in five lines

1. **Attention is already a mean.** Each token takes the average of all tokens' values, weighted by exp(query · key) and normalised. Copy every token three times and the output does not change (measured: recall 1.00 both ways). So attention obeys the project's averaging rule by construction. A volume's link is the same kind of mean, weighted by **distance** over a short reach; attention's is weighted by **content** over everything.
2. **A volume is a transformer with a distance mask.** Attention whose score is a fixed function of separation, cut at a reach, is a volume's link (relative-position bias). Nothing is missing in that direction except speed: what a transformer reads in one layer, a volume reads after the signal has travelled (L08).
3. **A transformer as a volume needs three extras,** each of which the tensor study measured: a summary that reaches every point (a ring-wide mean, L72), a product at each point for query · key (a twist or a second-ripple read-out, L98), and a normaliser (a ratio of two means, or inhibition). Rotary position codes in transformers rotate query and key arrows by an angle proportional to position: they are the twist join.
4. **Position:** a transformer has none until it is given a code; a volume's position is its place. A travelling signal turns *how long ago* into *how far away*, so a strip is a context window whose length is its geometry, and it grows by growing the strip (finding 6).
5. **In-context behaviour can be built from volume operations** (measured below), and it inherits the volume's density law: it holds while the link kernel is wider than the gaps between points, and fine vocabularies need even placement.

### Measured: an induction head as a travelling wave (`induction.py`)

Task: the current token appeared once before, 2-31 ticks ago; answer the token that followed it. Tokens are arrows at A evenly spaced angles. Strip of 32 ring slices (16m points each), one slice per tick of lag; each slice takes the density-averaged Gaussian-kernel mean of the previous one; each is read by the port as a first-ripple direction; the answer is the strip-wide mean of next-slice arrows weighted by exp(60 · match). 500 sequences, 3 strip draws per setting. Recall (median of 3 draws [min, max]):

| points | link width | ½x, 16 tokens | 1x, 16 | 3x, 16 | ½x, 8 | 1x, 8 | 3x, 8 |
|---|---|---|---|---|---|---|---|
| even | 0.3 rad | **0.12** [0.08, 0.53] | 1.00 | 1.00 | 1.00 [0.73, 1.00] | 1.00 | 1.00 |
| even | 0.6 rad | **1.00** | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| shaken 0.08 rad | 0.3 | 0.38 [0.25, 0.50] | 1.00 [0.97, 1.00] | 1.00 | 1.00 [0.36, 1.00] | 1.00 | 1.00 |
| shaken 0.08 rad | 0.6 | 0.77 [0.63, 0.82] | 0.99 [0.85, 0.99] | 1.00 | 1.00 [0.97, 1.00] | 1.00 | 1.00 |
| scattered | 0.3 | 0.08 | 0.19 | 0.46 | 0.15 | 0.42 | 1.00 |
| scattered | 0.6 | 0.07 | 0.09 | **0.19** | 0.13 | 0.22 | 0.39 |
| transformer, exact tokens (and copied 3x) | | 1.00 (1.00) | | | 1.00 (1.00) | | |

With 4 tokens every narrow-link setting recalled ≥ 0.78 except scattered ½x (0.28-0.32); with the wide link, scattered points fell to 0.31-0.66 even with 4 tokens.

- **Against the predictions.** Even rings at any density, predicted exact: **failed at ½x** with the narrow link (each slice has 8 points 0.79 rad apart and a 0.3 rad kernel, so each hop interpolates between too few points and turns the arrows by up to 44°). Widening the link to 0.6 rad fixed it (1.00): the same "finer than the sample" law as PR 293 and L44, now in a memory. Predicted that damage grows with lag: only weakly (the per-hop turns are fixed by the draw and partly cancel). Predicted fine alphabets fail first: confirmed (16 tokens are 22.5° apart, 4 tokens 90°).
- **A wide link is no cure for scattered points.** Over clumps, a wider mean turns into a bias: scattered 3x fell from 0.46 to 0.19 with the wide link. Even placement makes transport a quadrature; scattered placement makes it a sample.
- **What is given, not learned:** the match (a dot product of two arrows) and the exp weighting are hand operations here. By L98 the product needs a twist or a second-ripple read-out; by L72 the strip-wide mean is the volume's version of all-to-all reading. No school was run.

### What each form explains (for the cognition question)

A transformer explains **recall by content**: anything can find anything in one step, and order has to be added as a code. A volume explains **memory as a place**: the past is somewhere, its age is a distance, and reading it costs travel or a summary that spans it. The volume's in-context trick works for the same reason the transformer's does (a content-weighted mean) and fails for reasons one can see on the strip: links finer than the points, a vocabulary finer than the turn per hop, points in clumps. Brains have both: maps where neighbours are related, and long-range routes that bring distant content together.
