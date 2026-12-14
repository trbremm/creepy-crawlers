## 2026-12-14 02:45 — Prediction: two words for the genome, moved_by and keep

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L32 A body feels where its weight is from sole pressure, but not how fast it moves (pressure velocity and head acceleration failed in the loop). **Do:** keep velocity a named scaffold until a cue carr
  lesson L140 A checker and a builder judge form, not meaning: a trained door's "every 100 ticks" became a 10-tick genome that CUE and the grower passed (7-9 of 50); six animals bent into the body card's words
  lesson L141 Rewire a live ring only while its spark sits at the moved contact (one interval taught every beat, 123/123). A vote per ring (p+q counters) needs noise with a peak: behind BOLT's ear, ticks of 15
  reflex L163 (you changed autobrain/causal/GRAMMAR.md) A port's sign is its meaning; its size is forgiven: on 25 grown fish a steer gain typed for one body lost 6%, a shape rule lost more, a mirrored build starved (0.3 vs 36) until a b
  reflex L104 (you changed autobrain/causal/GRAMMAR.md) One extra zero on 001 opened a full eight-cue path to 010 in six parity clouds. Advancing both opened none. **Do:** test relative timing with a task-preserving cue and charge its t
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Owner 02:41: `RESEARCH: How to make the compiler and genome more powerful?` Session claude:kvy6fl, acting as Research Manager (coordinator role done by the same session; a Treasurer and six blind card writers are separate agents). Nothing is trained here.

**Uncertainty.** The bestiary as genomes ([README](../../bestiary/README.md), PR 378) grows back 5 of 89 hand lines on six creatures, and says four kinds of thing are missing (kept states, order, senses through own movement, several clocks) plus a second kind of gene. Which one addition buys the most lines per new word?

**Candidates, ranked by reach per new word** (my reading of the six hand references; a judgment, not a measurement):

| Addition | New words | Hand lines it could reach (of 89) | Why |
| --- | --- | --- | --- |
| What moves what in the body (`moved_by`), read backwards as a chain of corrections | 1 | about 20 | fly lean/level/steady/climb/turn and the three hinge lines; human servos; grasshopper charge; spider keep; tentacle depth and twist |
| A need that is a state (`keep ... at ...`) | 1 | the entry point for most of the above | upright, level, spacing, speed, stored jump |
| Order (`after`, `done_when`) | 2 | 3 to 6 | three `sequence` lines, two gates |
| A sense that speaks only while the body moves (`by_moving`) | 1 | about 8 | grasshopper peering (6), BOLT's listening at places |
| Several beats, no beat, a beat the world restarts | 1 | 1, and removes false organs | the human's `time_since` clock; 15 false organs come mostly from a forced beat |
| What the lineage found (twist, gains) | 1 | 2, by copying | not derived, only carried |

**Choice.** Prototype the first two together, because they are one idea: the card states the body's causal chain (which sense is moved by which sense or action); the designer inverts it, one line per link (`want(mover) = want(sense) - mover`); a need enters the chain at its own rung. `approach` stays; `keep` is the same thing for a state. Order gets a one-line rule and is counted separately. Grammar: [autobrain/causal/GRAMMAR.md](../../autobrain/causal/GRAMMAR.md).

**Lookup.** `python lookup.py genome body card keep order needs`, `... cascade setpoint ladder fly adders sequence order`: L140 (form is not meaning: confirm by round trip; so the fly is checked as a board and in the air, not only as lines), L163 (design rules hold per body plan; sign is measured), L147 (numbers on a card must be measured: the gains here are carried from the hand fly, and a birth-trial arm is a stretch), L06 (differences by a half-turn seam: the hand fly board already does this), L08 (one tick per join: the chain's lag is part of the result). Reused: the hand compiled fly board `volumes/boards/strip_fly.json` and `fly/fly.py` (world, exact adders, perfect eye) as references. Nothing on the shelf does "invert a causal chain".

**Leak, stated first.** I read all six hand references before writing the rules, so the rules are in sample. To keep one side honest, the overlays (`moved_by`, the needs) are written by six agents who get only the grammar note and the creature's body card, and are told not to open the hand references, the brains, the designer or this entry.

**Measure** (fixed now). A grown line *matches* a hand line when the verb is the same and the set of card ports it touches (senses and actions that are on the card; internal port names ignored) is the same. *Wiring only* = same card ports, another verb. Also reported: the old "by verb" count, lines grown that match nothing, and how many matched pairs keep who-feeds-whom.

**Predictions.**
1. Fly, blind overlay: 6 or 7 of 13 lines match (two locate, three or four add, one relay), 2 or 3 more by wiring only. The three brake lines do not regrow.
2. Six creatures: from 5 of 89 to about 20 matched, about 30 with wiring only. Human 2 or 3, grasshopper 5 + 2, spider 2, tentacle 1 or 2, BOLT 0 or 1.
3. Grown lines that match nothing: 10 or fewer (bending gave 15 organs).
4. Control, the same overlays with `moved_by` removed (each keep writes its muscle directly): half as many matches or fewer.
5. Compiler: the fly's grown lines lower to a board with the same graph as the hand board `strip_fly.json` (5 adders, 2 delayed feeds) and the two replay alike on the same inputs.
6. Live body (`fly/fly.py`, exact adders, perfect eye, 10 worlds of 20 s): the grown chain with the hand gains eats exactly what the hand board eats. Without the rate rung (tilt error straight to the wings) it crashes; with tilt and rate swapped it crashes.
7. Stretch, 50%: gains set from a birth trial (push each rung once, read how fast the rung above answers) eat at least half the hand board's fruit.

**What would change my mind.** If the blind writers' chains do not agree with the brains' chains (say the fly's writer puts flow under the wings directly), then the brain's chain is a design choice and not the body read backwards, and `moved_by` is the wrong handle. If the control (4) matches as many lines, the chain adds nothing over `keep`.

**Effort planned.** About 2.5 hours, 7 small agents, CPU only.
