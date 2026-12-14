## 2026-12-14 03:39 — Results: the genome language has one registry and a judge; 47 of 316 card keys were ever read

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L140 A checker and a builder judge form, not meaning: a trained door's "every 100 ticks" became a 10-tick genome that CUE and the grower passed (7-9 of 50); six animals bent into the body card's words
  reflex L50 (you changed added line matches ~select|chooser|policy) A chooser only pays if cases need incompatible actions: per-start best choices gave the third palm lift no more than the best fixed clock (8/12); BOLT's brake forecast matched alwa
  reflex L38 (you changed .github/workflows/repo-checks.yml) Generated files differ across machines: float32 exports move ~1e-6 between torch builds (broke the fly replay); CRLF made five boards look stale (retired L39). **Do:** pin exports 
  reflex L41 (you changed .github/workflows/repo-checks.yml) `main` moves fast; most conflicts on merging it are appends (65/70: journal, LESSONS.md, generated files). **Do:** merge `main` in, keep both sides, take ids from `lookup.py -next
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Session claude:9un2ls, Research Manager for the owner's `RESEARCH: How to grow the genome language in a scalable robust and consistent way. It must be iron clad language`. Predictions: [03:25](0325-prediction-an-ironclad-genome-language-one.md). Deliverables: [genome/SPEC.md](../../genome/SPEC.md) (language and growth rule), [genome/words.json](../../genome/words.json) (94 words), [genome/check.py](../../genome/check.py) (the judge, in `repo-checks`), page `docs/genome/`.

**Run.** `python genome/check.py` (0.8 s; no training, nothing random, no cue, no numpy). `--admit <word>` prints a word's scorecard, `--bless` rewrites `golden.json`, `margin.json` and `docs/genome/data.js`. Evidence kind: text compared with text (card, grown sheet, said-back card). No creature was run.

**What the judge found on today's main.**

| | Number | Rests on |
| --- | --- | --- |
| Distinct keys on the ten body cards | 316 | folded over port names and list positions |
| Keys the designer reads | 47 | reads recorded while `design.py` + `gaits.py` run on every card |
| Keys that are no word of the language (margin) | 256 | of those, 24 of 270 outside the 12-13 schema are used by two or more animals (first census) |
| Broken cards refused | 13 of 13 | the mutants of `autobrain/dna/mutants.py`, now without cue |
| Wrong-meaning cards refused by form | 0 of 3 | flee, slow beat, left/right swapped |
| Wrong-meaning cards whose say-back differs | 3 of 3 | two change the sentence; the swap changes only the copied sign text |
| Flips | 343 over 41 words on 5 cards | 38 words make a distinction; `version`, `body.mirror`, `senses.*.moves_with` never change a sheet |
| Words the sheet states back | 16 of 41 | the other 25 rest on one reader |
| Gene say-backs | 206 | pulse 4..16, vernier 2..200 by remainders |
| Front-door guard, 35 held-out requests | 23 right kept, 12 right sent to a person, 0 of 211 wrong kept | includes L140's "every 100 ticks" as a 10-tick gene |

**Against the predictions.**
1. At least 40% of card keys are read by no program: **right, and worse: 85%** (269 of 316).
2. Fewer than 30% of keys outside the schema are shared by two animals: **right, 9%** (24 of 270). The cards had already become private dialects.
3. At least two declared words are unobservable, guessed `head` and `tick_ms`: **half right.** Three are silent, and not the ones I guessed: `mirror`, `moves_with` and `version`. `tick_ms` is stamped on every port. `head` has one legal value, so it cannot be flipped at all.
4. `gaits`, `arrive` trial; `moved_by`, `keep` trial and scoped: **right, with two things I did not predict.** `arrive` is written by five animals and means a sense on one; on the grasshopper the designer turns a sentence into a port (its say-back reads "stops when its sense 'the world eats the leaf when the head is within 1.5 m while on its legs' fires"). And `keep ... at` reuses `at`, which already means where a port sits.
5. The 100-became-10 gene is caught by say-back and by nothing else: **right** for form; the guard also shows its price, 12 of 35 right genes need a person because the request computes the beat ("twice as fast as every 16 ticks").

**Not predicted.**
- Eight words of the 12-13 schema (arousal, the vigour levels, wave_amp, steer_gain, food_seen_level) change only the fish. By the two-animal rule they are trial words. The core that two animals share is a walker that turns toward something on one beat.
- The schema's leg rule sized *every* action of a walker as a leg ring. That, not only the missing fields, refused the pillbug's card (curl 1, drive 2 against 14). Fixed in `schema.cue`: the rule now holds for the action at the legs.
- Two words on the pillbug's lived genome are read by no program (`arousal`, `body_card`).
- The designer branches on prose in two places (`"mirror" in layout`, `at == "legs"`); a flip that appended two words to `layout` changed nothing, a flip that replaced it did.

**Applied.** Scorecards in SPEC.md "Applied on 2026-12-14". With `gaits`, `arrive`, `economy`, `costs.*` registered as trial words, the pillbug's two cards conform; `cue vet` and the judge accept the same four cards (fish, libbug, pillbug, pillbug_motor) and refuse the same 13 mutants. `bestiary/results/table.json` regenerated (the format now accepts the pillbug's card; nothing else moved).

**Adviser exchange.** The blind adviser's favourite (closed registry) and rival (open extensions, promote after two animals) were both already in the repository by accident: the bestiary's bend arm and today's cards. What the adviser changed: the "numbers nobody derives" bucket is watched (margin ratchet, 256 and may only shrink), units go in number names, and "state a fact twice and check it agrees" became the rule for truth (level 3). What I kept against the adviser: no generated accessors and no generated schema; the judge records reads instead, which needed no change to any reader. Its abandon condition stands as mine: if after two rounds of admissions more than a third of blind, truthful cards are still refused, the animals do not share a vocabulary at this grain.

**Sabotage (each must fail, each did).** A new key on a card (C1), an odd beat (C2), a new key in a shape file (C1), `arrive` as a sentence on the pillbug (C2), a changed beat without `--bless` (C5).

**Limits.** One designer layer traced (sheet); plan layer, body grower and lowering are untraced readers. Blind witnesses are prose. One agent held manager, project reading and Treasurer. Six of ten cards are outside the core and only noted, not fixed: their owners move what no word says under `cannot_say`, or propose the word.

**Effort.** About 20 minutes of wall time, one adviser call (56k tokens), no training, no compute beyond seconds. Treasurer's advice (same agent): stop here; the next return is on the plan layer's flips and on the translator, both owned elsewhere.

**Next (ranked).** (1) Trace the plan layer and the body grower, so `mirror` and `moves_with` are either shown to mean something or go to the margin. (2) The bud translator's acceptance test is G3 and G4 run through it. (3) `layout` and `at` as enums. (4) A birth trial instead of each typed number: `numbers` is the list of debts.
