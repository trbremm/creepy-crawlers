# Can volumes do what tensors do, and vice versa?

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
