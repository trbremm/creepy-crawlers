## 2026-12-09 10:29 — Low density: root-cause controls, design and predictions


Owner 12-09: "let's try to crack the density issue. Scalability is the most fundamental thing for our project." Cloud container (4 CPU).

**Observation that sets the design.** `library/density.DenseStrip` makes 2x and 3x by *copying* each of a part's 16 points (jittered),
but ½x by *keeping a random 8 of the 16*. Every point of a part has its own learned place (r, th, z) and its own drive (`base`), so the
points are 16 distinct neurons, not samples of a field. 2x keeps every neuron; ½x deletes half of them. The calibration thread found that
no scalar fixes ½x (log 0823); that fits a lesion better than a gain error.

**Controls** (`library/lowdens.py`, new; `SampledStrip` = DenseStrip with an explicit sampling plan per slice and links averaged per sender
slice). Conditions (part plan / field plan / jitter): m1; m1j (jitter .05); half (random 8 / random 8); half_even (every other point in
angle order); half_part_only (random 8 / 16 field); half_field_only (16 / random 8 field); **ids8_dens1** (8 random identities x2: 1x
density, ½ identities); **ids8_dens3** (8 ids x6, field x3: 3x density, ½ identities); boot16 (16 draws with replacement: 1x density, ~10
identities); m075; m2; m3; half_nojit. Parts: relay_avg, wave_body_avg, sum_avg (fly adder), seek_v3_avg; seeds 1-3; 3 clouds each.

**Predictions.**
1. Identity, not density: ids8_dens1 and ids8_dens3 fail about as badly as half; boot16 fails partly; m2/m3 fine.
2. half_part_only carries most of the loss; half_field_only little (field slices are uniform rings, their identities are equivalent).
3. half_even no better than half (the loss is which neurons, not the gaps).
4. half_nojit about as bad as half.
If 1 holds, the fix is to make points interchangeable: a part as a *continuous field* (place and drive as smooth low-frequency functions
of the angle, sampled fresh every batch), schooled at mixed density including ½x.
