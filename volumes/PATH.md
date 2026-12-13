# From a description to a running creature: where the compiler path stands

Map as of 2026-12-13 evening (main after PR 350). Survey: compiler thread, research ask "What parts of the workflow are still needed". One row per stage; **missing** means no code does it today.

| # | Stage | Code | State | Creatures through it |
|---|---|---|---|---|
| 1a | sentence -> genome (beat only) | `volumes/genome.py`, `autobrain/frontdoor/`, `autobrain/dna/schema.cue`, `python -m volumes grow` | automatic for one field (the beat); 7-9 of 50 held-out requests wrong but well-formed | beat rings (grown pillbug clock) |
| 1b | sentence -> body card | none (cards hand-written in `autobrain/bodies/`) | **missing** | - |
| 2 | body card -> wants sheet + capability plan | `autobrain/design.py`, `autobrain/gaits.py`, `volumes/ladder.py check` | automatic for the fish (8/8 lines); libbug and pillbug sheets fail ladder check (`does` step/arrive/turn_away, port code `pair` not in the ladder) | fish |
| 3 | plan -> wiring board (lowering) | `volumes/lower.py` | **fish template only** (`lower_twowant`, head included since 19:43); no lowering by `does` | fish, whole (0 gaps; = hand fish to 2e-15) |
| 4 | clashes, mutants, door, ranges | `volumes/clash.py [--mutants]`, `volumes/door.py`, `volumes/ranges.py` | automatic | fish |
| 5 | build / verify / native | `python -m volumes build|verify|run|native`, strip kernel, assemblies, ribbon kernel (`volumes/ribbon.py`) | automatic for strip/field and ribbon parts (`steer_s2`, `bearing_s2` exported); ops `max`, `threshold`; **no kernel for ring-of-columns parts** (`choose_avg_*`) | fish, whole (native verified) |
| 6 | board -> running toy | `volumes/toys.json`, `python -m volumes.toys build` | 5 boards (fly flight, 4 library-bug modules) | **no designed brain runs from a compiled board**; designed pillbug runs hand JS |
| 7 | growth and learning | genome vernier gene, beat learner, grown pillbug, products in the plane | separate from the compiler except the beat ring | - |

## What blocks a designed creature from running compiled, ranked

1. ~~**Ribbon kernel** (stage 5)~~ done 19:43 ([log](../log/2026-12-13/1943-ribbon-kernel-and-the-fish-head-the-designed.md)). The fish's head (`bearing_s2` ring, `steer_s2`) and the pillbug's `keep_off` (`steer_s1`) are ribbon-slice parts (`bug/vol.Ribbon`: leaky tanh with input gains and a read-out). The toys already run this form in JS (`docs/water` `Ribbon`). One kernel closes two of the fish's three gaps and one of the pillbug's.
2. ~~**`max` op**~~ done 19:43, with `threshold`. Still open for the fish: numeric head clashes and `bearing` as an arrow port (IR thread).
3. **Lowering by `does`** (stage 3): one template per kind (part, chain, ring, exact op), wired by port names, so libbug and pillbug lower without a creature-specific template. Needs the ladder to accept `step`, `arrive`, `turn_away` and code `pair` (IR thread).
4. **A toy that runs a designed board** (stage 6): the fish, once its head compiles, in a page next to the Python fish, replayed against it.
5. Later: ring-of-columns kernel (`choose_avg`), schooled `arrive` part (a school, not a compiler job), body card from a sentence (autobrain thread).

Progress on each item is logged in `log/` and summarised in the journal.
