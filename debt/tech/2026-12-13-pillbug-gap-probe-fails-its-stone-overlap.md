# Pillbug gap-probe fails its stone-overlap assert when rolling pays motor work

Kind: tech
Opened: 2026-12-13 12:06 by claude:qm5dzb
Area: 

## Owed


## Done when


## Thread
### 2026-12-13 12:06 · claude:qm5dzb · open

### 2026-12-13 12:06 · claude:qm5dzb · open
With createPillbug's default rollCost switched to 'motor' (BOLT motor work), pillbug/gap-probe.mjs fails 'body must not overlap a stone' (line 26). With 'flat' it passes. A direct check (12 gap runs, implant brain, both costs) found no overlap, so the failing case is one of the probe's own configurations (quiet or mirrored runs). Library default stays 'flat'; the toy uses 'motor'. Log 2026-12-13 12:xx.
