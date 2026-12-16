# A hybrid brain, in the project's way

Owner, 2026-12-13: `RESEARCH: a hybrid brain following the philosophy of this project`. Log: [2026-12-13 15:02](../log/2026-12-13/1502-hybrid-brain-volume-body-and-memory-with-an.md). Toy: [docs/hybrid/](../docs/hybrid/index.html). Builds on [tensorvol/README.md](../tensorvol/README.md) (volumes vs tensors and transformers).

## The answer

A hybrid brain here means: **everything with a place is a volume** (senses, body, a memory strip where how long ago is how far away), and **one transformer step** reaches across the memory by content (attention, written as what it is: a match-weighted mean). Kept in the project's spirit, the transformer step is not a black box. Its match is a schooled, density-averaged ring part. The mean is the same averaging rule every volume obeys. Every hand step is named.

Measured in a creature that must learn, within one day, which of 4 cues sends food to which of 4 places (200 days per setting, 3 seeds of the match part, ½x-3x, even and shaken points):

| recall by | steady days (dark trips found) | after two cues swap |
|---|---|---|
| exact attention (a transformer step, no position) | 1.00 | **0.00** |
| exact attention with a distance penalty 0.8 per slice (like ALiBi) | 1.00 | 0.37 |
| hybrid: schooled match + mean | 0.99-1.00 | **0.00-0.01** |
| hybrid + the strip's own fading | 0.97-1.00 | 0.25-0.32 |
| hybrid + fading to the 4th power | 0.82-0.96 | 0.86-0.90 |
| **hybrid, newest match wins** (search outward from now, stop at the first match) | **1.00** | **1.00** |
| last slice only (local links, one hop) | 0.34-0.38 | 0.34-0.42 |
| no memory | 0.24 | 0.25 |

1. **The hub carries.** With a schooled match part (3/3 seeds, error 0.01-0.05 of a 0-1 weight at ½x-3x) the hybrid recalls as well as exact attention, at every density tested (lowest 0.97, shaken ½x with fading).
2. **A mean cannot change its mind.** Attention averages every past lesson equally, so after a swap the old lessons outvote the new one and the creature walks to the old place (0.00-0.01). This is the averaged-state failure of L103, in memory.
3. **Forgetting trades memory for flexibility.** Making older slices count less fixes the swap only when it is steep (0.86-0.90), and then it forgets lessons that were only learned once (steady days fall to 0.82-0.96). A distance penalty in exact attention (0.8 per slice) gets 0.37.
4. **Order from geometry gets both.** Searching the strip outward from now and stopping at the first match recalls 1.00 on steady days and after the swap, at every density. The strip already orders memories by age; a search that travels along it meets the newest first. The cost is time: one tick per slice searched, 3.5 on average here (12 at the 99th percentile). A transformer has no such order and must be given one (position codes, recency penalties).

## What each part explains (for the cognition question)

- **The volume** explains *where and when*: places, bodies, and a past that has an order because it has a place.
- **The transformer step** explains *recall by content*: the same cue, anywhere in the past, can be found.
- **Together** they explain a dilemma animals face: remembering everything equally makes you stubborn, forgetting makes you fickle, and the way out here is to consult the most recent matching experience first. That choice is a stop-at-first-arrival, not a weighting.

## What is hand, what is schooled, what is volume

| piece | made of | status |
|---|---|---|
| memory strip (two rings per slice, density-averaged links 0.6 rad, field-port read) | volume (geometry) | hand-built, measured ½x-3x |
| match (does this slice's cue equal now's cue?) | volume, schooled (`match_school.py`, 3 seeds) | research part, not on the shelf |
| mean over the strip | the averaging rule (L72's ring-wide mean) | hand operation |
| newest match wins: scan and latch | hand operation (a travelling search plus a latch; the shelf's bit ring could latch) | scaffold to replace |
| eye, steering, path integration, end-of-trip reveal | hand scaffolds | named |

## Not shown

- The scan-and-latch is a hand rule. A schooled version needs a part that stops a travelling search at the first match; choosing is the skill schools have not made (L15), but this choice is by **arrival order**, not between equals, which may be easier.
- Only 4 cues and 4 places; nothing on near-equal cues, longer days than the strip, or a creature whose own movement decides what it sees next beyond the walk.
- Without path integration (an earlier smoke run, 30 days, seed 1) exact recall reached only 0.675 of dark trips: the body, not the memory, limited it (L01).

## Rerun

```
SEEDS=1,2,3 python hybrid/match_school.py
python hybrid/creature.py;  REV=1 python hybrid/creature.py
ARMS=H_fade4,H_first TAG=_more python hybrid/creature.py;  REV=1 ARMS=Ed,H_fade4,H_first TAG=_more python hybrid/creature.py
python hybrid/export_js.py     # the toy's match part
```
