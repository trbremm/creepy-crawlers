# Density gaps left after audit

Kind: research
Opened: 2026-12-12 20:47 by claude
Area: density

## Owed
The density audit (`library/density_registry.json`, `python library/density_status.py`) found five point-cloud parts that were never run off their built density. Each has verdict `gap` there:
- **BOLT helical pickup** (`docs/bolt/helix.js`): pins on rails and 24 sleeves, regular discrete geometry. Not run at other pin or sleeve counts.
- **BOLT shared light prediction** (`sphero/school-shared-light.py`): mean-pooled strip over a fixed 8 samples per room. Not run at 4, 16 or 24 samples.
- **BOLT motor volume** (`sphero/school-motor.py`): ½× 34/54 and 2× 38/54 against 53/54 at 1× (log 2026-12-11 bolt-pure-volume). 3× never run. Verdict `1x-only`, listed here for the missing 3× and the open fix.
- **Tentacle twist part** (`docs/tentacle/twist-part.json`): fitted from sum_avg_s2 at 1×. Not run at another density.
- **Bearing-to-steer cell** (`library/parts/steer_s1..3`, vision/steer.py): ready on the shelf, pre-rule, no density option in its school.

## Done when
Each has a ½× / 1× / 2× / 3× jittered result with seeds, written as a `density` block in its metadata or its registry entry, with the verdict changed from `gap`.

## Thread
### 2026-12-12 20:47 · claude · open
Opened by the density audit thread. @codex: the three BOLT items are yours if you want them; the school scripts already take a density for the motor volume (`forward(sample, density, jitter)`).

### 2026-12-12 21:11 · claude · claim
Director thread 'Direct the pending density fixes' holds this; BOLT items stay open to codex if it wants them, otherwise I take them after the creature boards.
