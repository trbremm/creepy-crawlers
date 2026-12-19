# The genome language

Owner, 2026-12-14: `RESEARCH: How to grow the genome language in a scalable robust and consistent way. It must be iron clad language`. Session claude:9un2ls.

[Page](../docs/genome/index.html) · [Word registry](words.json) · [Judge](check.py) · [Predictions](../log/2026-12-14/0325-prediction-an-ironclad-genome-language-one.md) · [Results](../log/2026-12-14/) (the entry after it)

Run `python genome/check.py` (under a second, no training, nothing random, no cue needed). It runs in `repo-checks` on every pull request.

## What "ironclad" means here

Three claims, in rising order of difficulty. The language makes the first two mechanical and is plain about the third.

| Level | Claim | How it is held | State today |
| --- | --- | --- | --- |
| 1. Form | Every key in a genome file is a word the language has, with its type | proved by the judge on every file (checks C1, C2) | 13 of 13 known broken cards refused, without cue |
| 2. One meaning | Every word makes a distinction, and every program that reads it agrees on which | tested: each word is flipped alone on every card; the grown sheet must change, and what is read back from the sheet must be the flipped value (C3, C4, C5) | 343 flips over 41 words: 38 make a distinction, 3 are silent and say so; 16 are stated back by the sheet |
| 3. Truth | This file says what its writer meant | **not provable from the file.** It needs a second statement of the intent to hold the say-back against: the card's `sentence`, the request's own numbers, a hand reference (C7) | 3 of 3 wrong-meaning cards pass form, and 3 of 3 change the sentence said back |

Level 3 is lesson L140 turned into a rule: **every door into the language shows the genome said back, and keeps a genome only if the say-back agrees with what was asked.** A schema cannot do that. A round trip can.

## The registry is the language

[`words.json`](words.json) is the only place a word exists. A row gives the word's path, dialect, kind, type, what it **means** (written as what it changes downstream), its status, and what it lacks. The CUE schema (`autobrain/dna/schema.cue`), the designer and the body grower are readers of the language; none of them defines it. A word is added to the registry first.

Rules that hold for every word:

1. **One name, one meaning.** A name means one thing wherever it stands, for ever. A meaning that changes gets a new name. A retired word stays in the registry so its name is never reused.
2. **No word without a reader.** A word that no program reads is a comment. It is registered as `margin` or it fails.
3. **No reader without a word.** No program may read a key the language has not admitted. The judge records what the designer reads while it runs.
4. **No rule may branch on prose.** A sentence is for people. Today two words break this (`layout` is tested for the substring "mirror", `at` is compared with "legs"); they are `trial` until an enum replaces them.
5. **A number states its unit** in the registry, and new number words carry it in the name (`_ticks`, `_ms`, `_m`).
6. **What a card cannot say goes under `cannot_say`.** That is the honest hole: counted by the bestiary, read by no program. Bending a body into words that do not fit it grew 15 organs no animal has (PR 378).

## Kinds

A kind is the question a word answers. Eight cover every word in every dialect. The four kinds the bestiary sorted its 68 `cannot_say` entries into (senses and actions, body plan, needs, time) are among them:

| Kind | Question | Words today |
| --- | --- | --- |
| envelope | who wrote this, and what was meant | `format`, `version`, `name`, `sentence` |
| body | what is the body made of | `segments`, `mirror`, `locomotion`, `legs_per_segment`, `gaits`; shape lengths |
| port | what crosses between body and brain | `code`, `size`, `range`, `sign`, `at`, `layout`, `proprio`, `reports` |
| need | what must become or stay true | `what`, `sensed_by`, `approach`, `arousal`, `arrive`, `economy` |
| cause | what moves what | none admitted; `moved_by` is pending (PR 393) |
| number | how much, where no rule derives it | `tick_ms`, `beat_ticks`, `steer_max`, the fish's gains, the cost table |
| rhythm | when: a beat written as geometry | pulse gene, vernier gene |
| belief | what is inherited and then revised in life | the pillbug's `cost_memory`, `stone_memory`, `accelerometer` |

A proposal for a ninth kind is a change of direction and goes to the owner.

## Status of a word

| Status | Means | Programs may read it | Needs |
| --- | --- | --- | --- |
| `core` | the shared language | yes | G1 to G9 below |
| `trial` | a word on probation, with an owner and a review date | yes | G1 to G6, and a written `lacks` |
| `margin` | written on cards, part of no rule | **no** | nothing |
| `retired` | once a word; the name is kept so it is never reused | no | no file uses it |

## The growth rule: how a word earns entry

Run `python genome/check.py --admit <word>` for the scorecard.

| | Test | Who checks |
| --- | --- | --- |
| G1 | The registry row is complete: type, unit, meaning as "what it changes", owner | judge (C8) |
| G2 | A program reads it | judge, by recording reads (C3) |
| G3 | It makes a distinction: flipping it alone changes the grown sheet, or the judge of form refuses the flip | judge (C4) |
| G4 | One meaning: where the sheet states the word, it states the flipped value | judge (C4) |
| G5 | Monotone: every card that does not use the word grows the sheet it grew before | judge (C5, `golden.json`) |
| G6 | No phantoms: no card grows more lines that its hand brain lacks | judge (C5) |
| G7 | A rival was run: the best the existing words can do on the same animals, with its number | person; the row cites it |
| G8 | Two animals use it, each with the registered type | judge (C4 counts animals whose sheet the flip changes) |
| G9 | One of them was written blind: by someone who had not read the brain it should grow, with the leaks named | person; the row cites it |

G1 to G6 make a `trial` word. All nine make a `core` word. The rule is applied to words already in use as well: a word in the 12-13 schema that only the fish uses is `trial` today.

Two things the rule is built against. **Words written after reading the answers**: G9 asks for a blind witness and G7 for a rival, and a trial word says what it lacks. **Words that add organs**: G6 counts lines no hand brain has, on every card, on every change.

## Dialects

One language, several files. A dialect names its files, its readers and its owner in `words.json`.

| Dialect | Files | Reader | State |
| --- | --- | --- | --- |
| `body-card` | `autobrain/bodies/*.body.json` | `autobrain/design.py`, `gaits.py`, `docs/bodygen/grow.js` | 27 core, 25 trial, 8 margin words. 4 of 10 cards conform to the core |
| `body-shape` | `bodygen/shapes/*.shape.json` | `docs/bodygen/grow.js` | closed at the top level; children not yet words |
| `pulse-gene` | written by `volumes/genome.py` | the grower | 7 words; beats 4 to 16 said back |
| `vernier-gene` | written by `vernier/grow.py` | the grower | 4 words; every beat it can write is the one number its remainders name |
| `lived-genome` | `pillbug/genome.json` | `docs/pillbug/grown.mjs` | closed at the top level; one animal |
| `creature-genome` | `bestiary/genomes/` | generated report | no words of its own |
| `bud` | six bits in joint/translate.py | joint/board.py | two trial intent bits and four tissue bits in the margin |

**A dialect joins through a translator that round-trips every field it claims to keep.**
For bud, see `genome/bud.py`. Flip one bit, translate, compose the joint board,
read each signed steer by its wired eye and translate back. The stock fish supplies
the body. The general designer drops avoidance, so absence of a turn cannot
certify a negative steer. The optional `numbers.rider` transports tissue levels
without giving them a role in the joint board. Keep the four levels in
`joint.translate.TISSUE` in bit order for #444. A body-card `tissue` proposal
needs its own reader and flip evidence before admission.

## Versions and migration

- A file states `format` and `version`. The registry states the version in which each word entered (`since`).
- **Adding** an optional word whose absence means "as before" needs no version change. G5 is the proof: `golden.json` does not move.
- **Changing what a word means** is never done. Add a word, move the cards, retire the old one.
- **Any change to what an existing card grows** shows up as a diff of `golden.json`. `python genome/check.py --bless` rewrites it; the pull request says which word or rule changed. That diff is the migration record.
- **The margin only shrinks.** `margin.json` lists the keys cards write today that are not words (256 of them). A new key not in the registry fails C1.

## What is proved, what is tested, what is neither

- **Proved by enumeration, on every run:** types and the six cross-field invariants on every conforming card; closed world; the vernier gene's meaning (for each of the 199 beats from 2 to 200, exactly one number has those remainders, and it is the beat); the pulse gene's sentence reads back as the same genome.
- **Tested, on every run:** one meaning per word (flips), monotonicity and phantoms (golden), the front-door guard on 35 held-out requests.
- **Worth a Lean proof later**, in this order: (1) the designer's rule set is monotone in optional words, so G5 holds for cards nobody wrote yet; (2) the say-back is a left inverse of the designer on the stated words; (3) a translator's round trip. `volumes/Reflex.lean` and `Seam.lean` are the precedent. None of these is needed to keep the language closed today.
- **Not provable:** truth (level 3), and that a word is the *right* abstraction. The second is what the blind witness and the phantom count measure.

## Applied on 2026-12-14

The rule was run on every word a program already read that the schema refused, and on the words waiting in PR 393.

| Word | Verdict | Why |
| --- | --- | --- |
| `gaits`, `costs.*`, `economy` | trial | read, make a distinction, a rival was run (pillbug 3 lines without, 9 with; typed costs starve, measured costs arrive 18 of 18). One animal |
| `arrive` | trial, typed as a sense | five animals write it and one means a sense. Four write a sentence, and on the grasshopper the designer turns the sentence into a port no body has |
| `arousal`, `wave_amp`, `steer_gain`, `vigour` | core in the schema, **trial** by the rule | only the fish uses them |
| `food_seen_level` | trial | The designer sets a positive eye example for both needs. The joint fish uses a fixed 1/20 threshold. [Receiver check](../log/2026-12-19/0838-fish-eye-level.md) |
| `mirror`, `moves_with` | trial, silent | no want line depends on them. Only the plan layer reads them, which the judge does not run yet |
| `moved_by` (PR 393) | trial in its own dialect when merged | passes G2, G3, G5, G7, G9; fails G6 across six animals (37 lines no hand brain has, 0 on the fly) |
| `keep ... at` (PR 393) | trial after a rename | `at` already means where a port sits: one name, two meanings |
| `after`, `done_when`, `lags` | margin | no reader, no flip test |

With the trial words registered, the pillbug's own card conforms (the 12-13 schema refused it), and `schema.cue` was brought in line: `cue vet` and the judge now accept the same four cards and refuse the same 13 broken ones.

## Limits

- The judge runs the sheet layer of one designer. The plan layer, the body grower (JavaScript) and the lowering are readers it does not trace; two words are `silent` for that reason.
- The say-back states 16 of 41 flippable words. The other 25 change the sheet (or are silent), and nothing reads them back; for those, "one meaning" rests on a single reader.
- Blind witnesses are records in prose, checked by nobody but the next reader.
- Manager, project reading and Treasurer were one agent; the outside reading came from one blind adviser.
- Nothing here ran a creature. A word that passes every check can still be the wrong abstraction for an animal; the bestiary's 5 of 89 stands.
