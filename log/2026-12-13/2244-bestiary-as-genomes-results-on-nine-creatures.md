## 2026-12-13 22:44 — Bestiary as genomes: results on nine creatures

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L22 DAgger rounds never helped the leg schools; growing generations from a parent field part did. **Do:** keep round 0 and grow from the best parent (`INIT=`). ([leg schools])
  lesson L27 A whole creature can starve on any jittered cloud, even at 1x, while each part passes alone. **Do:** test the creature on jittered clouds at ½x-3x, not only the exact 1x sample. ([reference bug])
  lesson L147 A cost moves a choice only through a sense of its cause, and is learned right only if that cause is sensed: a pillbug learning costs from its tiredness blamed start-up and slope on the floor (hil
  reflex L140 (you changed autobrain/bodies/biped.body.json) A checker and a builder judge form, not meaning: a trained front door turned "every 100 ticks" into a 10-tick genome that CUE and the grower passed (7-9 of 50, 3 seeds). **Do:** co
  reflex L110 (you changed autobrain/bodies/biped.body.json) Design rules hold per body plan: fish rules rebuilt the fish sheet (8/8) but found 0/6 bug lines (5/6 after 3 general rules); part picking carried over, but chose a flipped-sign tu
  reflex L104 (you changed autobrain/bodies/biped.body.json) One extra zero on 001 opened a full eight-cue path to 010 in six parity clouds. Advancing both opened none. **Do:** test relative timing with a task-preserving cue and charge its t
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Session claude:ox8z4o. Predictions: LOG 2026-12-13 22:34. Write-up: [bestiary/README.md](../../bestiary/README.md). Page: `docs/bestiary/genomes.html`.

**Run.** `CUE=/tmp/cue/cue python bestiary/grow.py` (cue v0.12.0; 0.7 s; deterministic, no seeds). Then `python autobrain/design.py autobrain/bodies/fish.body.json --clash` for the fish board. Six readers (subagents, one per creature) wrote `autobrain/bodies/{hopper,spider,fly,bolt,biped,tentacle}.body.json` (body and world first) and `.hand.json` (brain second). New code: `bestiary/grow.py` (vet, grow, compare, bend, beats, genome files). Nothing in `autobrain/`, `volumes/` or `vernier/` changed except the twelve new card and reference files.

**Numbers** (`bestiary/results/table.json`):

```
fish      hand  8  vet refuses 0  as written 8 exact
libbug    hand  6  vet refuses 0  as written 5 exact
pillbug   hand  9  vet refuses 2  as written 2 exact, 7 by verb, 2 extra
hopper    hand 17  vet refuses 2+ as written 5 exact, 1 extra; bent (11 bends) 5 exact, 0 extra
spider    hand 11  vet refuses 3+ designer stops (beat is null); bent (14) 0 exact, 1 by verb, 4 extra
fly       hand 13  vet refuses 2+ designer stops (need sensed by nothing); bent (12) 0, 0, 3 extra
bolt      hand 21  vet refuses 3+ designer stops (no wave_amp); bent (17) 0, 0, 3 extra
biped     hand  9  vet refuses 2+ designer stops (no wave_amp); bent (19) 0, 1 by verb, 2 extra
tentacle  hand 18  vet refuses 3+ designer stops (no wave_amp); bent (16) 0, 0, 3 extra
six new: 89 hand lines, 5 exact as written, 5 exact bent, 7 by verb bent, 15 extra, 89 bends, verbs known 63
cannot_say: senses and actions 24 (6 creatures), body plan 17 (6), needs 14 (6), time 10 (6), numbers 3 (3)
beats: 16 -> pulse ring of 8 with seam (4 uses); 5 -> vernier 2,3; 50 -> 7,8; 72 -> 8,9; 380 -> 19,20; all replay and pass #VernierGene
fish board (main today): generated plan 4 pass, 1 fail, 3 not runnable; hand plan 5 pass, 0 fail, 3 not runnable
```

**Against the predictions.** 1 wrong (0 of 6 accepted, not 2; the pillbug's own card is refused too). 2 right in direction, too kind to the spider (0, not half). 3 right: bending recovers nothing and grows 15 false organs. 4 right, plus two things I did not predict: "no rhythm" cannot be said, and a touch-restarted stride has no gene. 5 right.

**What it says.** The verbs are mostly there (63 of 89). The card format describes one kind of animal: segments, a head in front, one beat, a thing to go toward. Missing kinds, each in all six: needs that are states to keep, order between needs, senses that inform only through the animal's own movement or marks, several clocks. Separately, each reader listed brain features no body could ask for (found by search or by a failed school): history, which belongs in a second kind of gene like the pillbug's inherited cost belief.

**Odd or weak.** One reader per creature and the same reader wrote card and reference; leaks named in each card's `source`. Exact matching depends on names (pillbug 2 exact vs 7 by verb). The fish generated plan now fails one clash that it passed at PR 321 (the IR thread tightened the head clashes since); not investigated here. The container clock runs behind the wake times, so the stamps of both entries are early.

**Effort.** About 70 minutes elapsed; six reader agents, roughly 765k tokens between them (their own reports); my own share not metered. Treasurer and coordinator roles were held by the manager (same agent, disclosed); no blind outside adviser. Expected value was "a list of missing words"; actual was better: the bend control turned the list into a claim about kinds.

**Next.** (a) A second reader for two cards (BOLT, human) before anyone builds on them. (b) The smallest format change that would let one more creature grow back: a `keep` need (a state and its band) on the fly's level flight or the human's upright, with the designer rule that follows. (c) Order between needs, tested on the grasshopper, where the walking half already grows.
