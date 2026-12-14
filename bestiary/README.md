# The bestiary as genomes

Owner, 2026-12-13: `RESEARCH: Genomic version of the bestiary`. Session claude:ox8z4o.

Page: [The bestiary as genomes](../docs/bestiary/genomes.html). Log: [predictions](../log/2026-12-13/2234-prediction-the-bestiary-written-as-genomes.md), results (the entry after it). Rerun: `python bestiary/grow.py` (under a second; set `CUE=/path/to/cue` for the schema checks). Nothing is trained and nothing is random.

## What "genome" means here

Three layers already existed, each with one or three examples:

| Layer | Where | Says |
| --- | --- | --- |
| Body card | `autobrain/dna/schema.cue` `#Body`, `autobrain/bodies/*.body.json` | senses, actions, needs, the numbers no rule derives |
| Beat gene | `#Genome` (`volumes/genome.py`), `#VernierGene` (`vernier/`) | one rhythm, grown as a ring or as two rings with a re-entry |
| Lived genome | `pillbug/genome.json` | what is inherited as belief and then learned in life |

A creature's genome file (`bestiary/genomes/<name>.genome.json`) points at its card, its beats as genes, and records how much of the hand-wired brain grows back from the card today. Round trip: card, then the designer as merged (`autobrain/design.py` + `gaits.py`), then want lines, compared with a hand reference written first.

## Result

Nine creatures. Fish, library bug and pillbug are the three the designer's rules were written on. Six are new: grasshopper, spider, fruit fly, BOLT, walking human, tentacle. For each new one a reader wrote the card from the body and world first and the hand reference from the brain second.

| Creature | Hand lines | Format accepts the true card | Grown back, true card | Grown back, card bent to fit | Organs grown that it lacks (bent) | Forced changes | Beat |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Fish | 8 | yes | 8 | 8 | 0 | 0 | 16: ring of 8 |
| Library bug | 6 | yes | 5 | 5 | 0 | 0 | 16: ring of 8 |
| Pillbug | 9 | no (2 fields); yes since 12-14, [genome/SPEC.md](../genome/SPEC.md) | 2 exact, 7 by job | same | 2 | 2 | 16: ring of 8 |
| Grasshopper | 17 | no | 5 | 5 | 0 (1 before bending) | 11 | 16: ring of 8; sway 72: rings 8 and 9 |
| Spider | 11 | no | designer stops | 0 (1 by job) | 4 | 14 | none |
| Fruit fly | 13 | no | designer stops | 0 | 3 | 12 | 5: rings 2 and 3 |
| BOLT | 21 | no | designer stops | 0 | 3 | 17 | 5 and 50: rings 2,3 and 7,8 |
| Human | 9 | no | designer stops | 0 (1 by job) | 2 | 19 | 380: rings 19 and 20 |
| Tentacle | 18 | no | designer stops | 0 | 3 | 16 | none |

Six new creatures together: **5 of 89** hand lines grow back, all five the grasshopper's walking, which it shares with the library bug. Bending every card into the schema's own words (89 forced changes by fixed rules) brings back **no further line** and grows **15 organs no animal has**: a clock, a travelling wave and a mix for a ball, a fly and an anchored arm. Yet **63 of 89** hand lines use verbs the designer already knows.

**Behaviour.** Only the fish lowers to a board. On today's main its generated plan passes 4 clashes, fails 1 and cannot run 3; the hand plan passes 5 and cannot run 3 (fixed inputs, isolated board, not a live body). For the other eight the round trip stops at want lines. No creature was run on a fresh world here.

## Against the predictions

1. Strict vet accepts 2 of 6: **wrong, 0 of 6**, and it refuses the pillbug's own card (`gaits`, `arrive`): the schema lags the designer.
2. Under 40% of lines back: **right, 6%.** Grasshopper 29% (I said about half), spider 0 (I said about half).
3. Words are not the gap: **right.** 0 lines from 89 bends.
4. Beats: the pulse gene says 4 of 9 rhythms found (three animals share the 16). The vernier gene says the other 5 (5, 5, 50, 72, 380 ticks) and all replay exactly, on 5 to 39 cells. Two animals have no rhythm at all, and the gene has no way to say "none". Not predicted: the human's stride is restarted by touch, and no ring gene has an input that restarts it.
5. Behaviour only for the fish: **right.**

## What the genome cannot say

The cards list 68 things with no word (`cannot_say`). Every one of the six new creatures has entries in each of four kinds:

| Kind | Entries | Examples |
| --- | --- | --- |
| Senses and actions | 24 | a triple, a wrapping angle, a place; a thread that is an event in the world and later a thing sensed; muscles in opposing pairs; a list that grows |
| Body plan | 17 | a ball with no head, wings, an arm fixed at its root, a trunk on two legs; walk plus one jump |
| Needs | 14 | keep upright, fly level, keep 45 cm beside, hold a speed, measure a distance; do this, then that |
| Time | 10 | two rhythms, an odd beat, senses each late by their own amount, three tick rates |

Read as cognition, the format describes one animal: **a row of segments with a head that goes toward a thing it senses, on one beat.** What the six add:

- **Needs that are states, not things.** `approach: true/false` assumes the wanted thing is somewhere else. Balance, level flight, a spacing and a set speed are wanted *values of the body's own state*. This is the pillbug's tiredness and need for cover again (L144, L147).
- **Order.** Grasshopper, spider and tentacle each have a `sequence` line, written by hand in all three. A genome with needs but no "then" cannot ask for it.
- **Senses that inform only through the animal's own movement or marks.** Peering, comparing a hum across places, reading thread laid earlier. The card lists what a receptor reports at one tick. These report nothing at one tick.
- **Several clocks, and clocks the world resets.**

Each reader also listed what **no body description could ask for**: the bug's leg twist found by search, a gain of 8 to clear a relay's noise floor, a goal painted on the eye as a pretend light so the shelf eye could be reused, two opposite twists into an adder to make a product, 20 evolved gains. These are records of what was tried. A genome for the whole bestiary needs that second kind of gene: what the lineage found out, as the pillbug's `cost_memory` prior already is.

## Limits

- One reader per new creature, hand reference and card by the same reader (card first; the leaks are named in each card's `source`). No second reader. Three readers found that the toy page runs something other than expected (BOLT, human, tentacle); the references follow the page.
- "Grown back exactly" needs the same want path and port names; "by job" counts verbs only. The pillbug scores 2 exactly and 7 by job on the same sheet.
- The designer was never meant to cover these bodies. 0 of 89 measures the distance, not a fault.
- `cue vet` reports the first refusals, not all; the counts of refused fields are lower bounds.

## Asks (in `debt/research/`)

To the format's owner ("Design brains automatically from senses and actions"): needs as kept states, order between needs, `none` and several beats, the fields the designer already reads. To the beat ask already open: the bestiary supplies five rhythms only the vernier gene can say. To "Grow procedural bodies for compiled brains": the nine cards and `bestiary/genomes/` are the bodies to draw from; `body` on six of them carries true fields the schema refuses.
