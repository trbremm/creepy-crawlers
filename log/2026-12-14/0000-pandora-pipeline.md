# What Pandora can reuse from the lab

[Pipeline](../../pandora/PIPELINE.md) · [Body plan](../../pandora/T1_BODY.md)

Survey on 14 December 2026. Working checkout `claude/part-library`,
HEAD `518229e2` with extensive local changes. I also read the local
`origin/main` snapshot at [8f3d5b05](https://github.com/trbremm/creepy-crawlers/tree/8f3d5b050a587883e5199ca4e31313b2be1555f5).
These versions supply different parts. No fetch, merge, model call,
publication or device connection was needed for this survey. The local
research queue records earlier work on robot genomes, shelf grammar
and Pandora integration. Those results are starting points.

## Decision

Two questions competed. Should Mendel first learn to generate more
genomes? Or can Pandora establish that the receiver gets what the writer
meant? The physical [seventh choice](0000-first-body.md) depended on a
handwritten forecast and ranking path. A better writer cannot fix a
reader that never uses a gene. I tested the second question first.

Before the check I expected a changed wants sheet to invalidate the old
plan and four tissue fields to disappear in the existing bud translator.
The rival was a complete six-bit round trip through the body card. The
local director notebook holds the prediction under pandora-want-pipeline-01.

## Observations I repeated

| Check | Result | Decision |
|---|---|---|
| Local Pandora inventory and coverage | 3,632 operations in this working tree, all with Pandora adapters. The neural Pandora operation still awaits a supplier. | Search is useful. A registered route alone cannot establish embodied intelligence. |
| Local Mendel bank | 8 recipes, 16 within-language pairs. Both regression tests passed. Two grating recipes agreed after every single common edit and separated on 14 of 90 joint edits. | Keep parent, recipe, build and effect separate. Compare silent combinations before pruning. |
| Archived genome judge | 105 registered words, 10 body cards, 4 conforming to core. All 13 malformed fixtures rejected. Three wrong-meaning fixtures passed form and changed the read-back. The BOLT card is outside the core in eight places. | The Python judge ran successfully. CUE itself was unavailable on PATH. Require meaning and behavioural checks beyond form. |
| Archived language ladder | The eight-line fish sheet and its plan passed with warnings. The plan reports zero gaps and eleven hand rules. Changing only the sentence, recanonicalising and reusing the plan failed its sheet hash. | Reuse the contract and plan binding. Check actual suppliers separately. A passing plan may still contain behavioural scaffolding. |
| Archived joint translator | In 64 bud cases the first two bits returned 64/64 each. Four tissue bits returned 0/64 each. An auxiliary rider restored all 64 whole strings. The designer ignores those carried values. The reverse translation mapped 0 of 5 simulated BOLT needs. | Round-trip success can conceal a missing consumer. Retain the residue. A BOLT translation needs its own reader. |

The initial selective extraction omitted school ranges, assembly metadata
and three reader files. I restored the missing files from the same commit
and repeated the checks. The first changed sheet also failed formatting.
Canonical UTF-8 isolated the hash mismatch. No claim is made about a full
build or a CUE run. The available CUE schema defines body, pulse and
vernier constraints. Its pulse definition is not a general brain validator.

## Capability map

These are source and evidence leads. Only the checks above were rerun.
Paths marked **main** belong to the pinned snapshot. Use `git show 8f3d5b05:PATH`
when the current checkout lacks a file.

| Question | Existing work | What can travel and where it stops |
|---|---|---|
| What did the owner want? | [Text shelf](../../agent_shelf/README.md), [Pandora audit](0000-pandora-anatomy.md), [Needs](../../pandora/needs.py) | Carry intent, stopping point, disputed evidence and links between attempts. Learned phrases require examples. Model nominations remain proposals. |
| What does a need require? | **main** `autobrain/design.py`, `volumes/ladder.py`, `volumes/PLAN_ir.md` | Reuse body card → wants sheet → capability plan → wiring → artifact. The fish designer used a fish template. Its result does not demonstrate a T1 compiler. |
| What can a word change? | **main** `genome/SPEC.md`, `genome/words.json`, `autobrain/dna/schema.cue`, `joint/translate.py` | Registry defines meanings. CUE checks constraints. A second reader tests intent. The G1–G9 admission rules require an observable effect, compatibility and independent evidence. |
| What can T1 report? | **main** `autobrain/bodies/bolt.body.json`, [hardware](../../sphero/hardware.py), [timing](0000-knock-t1-result.md) | The card describes a simulated floor, timing and sensors. It explicitly lists vocabulary gaps including rolling and channel delays. Check each sense on the individual. |
| Can a part actually run? | [Shelf](../../PARTS.md), [builder](../../volumes/BUILDER.md), [runtime](../../volumes/portable.py) | Verify declared units, sign, delay, density, state and kernel. Recurrent field execution exists. Cached scalar answers cannot establish live field learning. |
| Does history matter? | [Shelf grammar](../../shelf_grammar/MEMORY.md), [memory](../../memory/latch.py), [plasticity](../../neurons/plastic.py) | Use the same present with different histories, then test a future read. A table or habituation result is a control for a different job. |
| How can one individual grow? | [Toddler growth](../../biped/PLAN_toddler_growth.md), **main** `nursery/README.md`, `nursery_reader`, `nursery_refit`, `first_forecast` | Preserve state, compare candidate and parent on the same fresh moves and date the first useful forecast. Nursery uses a scripted drive and a statistical reader. Its simulated individual is distinct from T1. |
| Can one discovery help the next? | **main** `ouroboros/README.md`, `scavenger/README.md`, `babel/README.md` | Reuse a discovered distinction in a second investigation. Compare the value of a probe under a finite budget. Change sender and receiver separately when communication fails. Each source tested a narrower task. |
| Who keeps what? | [Curators](../../curators/README.md), [Mirror](../../mirror/README.md), [director](../../spawn/README.md) | Librarian retrieves a method. Mendel keeps recipes and interventions. DARWIN checks whole creatures. Mirror asks where the behaviour came from. Keep these functions off the live control path. |

## Replay

From the current working tree run the first four commands. In an isolated
copy of revision `8f3d5b05` run the remaining commands. The local survey
copy at `spawn/local/pandora-pipeline-01` includes the selected readers,
fixtures, and the changed sheet. The translator writes a derived result
in that copy.

~~~powershell
python -B -m pandora organs
python -B -m pandora coverage
python -B mendel/bank.py check
python -B -m unittest mendel.test_bank

python -B genome/check.py
python -B -m joint.translate
python -B -m volumes.ladder check volumes/ladder/twowant2.sheet.json volumes/ladder/twowant2.plan.json
python -B -m volumes.ladder check changed.json volumes/ladder/twowant2.plan.json
~~~

For the final negative control, copy the sheet, set only its top-level
`sentence` to `An unrelated question` and write the result with
`volumes.ladder.canon` as UTF-8 bytes to `changed.json`. Expect one
sheet hash error. Reopen when a new reader consumes tissue or T1 effects.
The first change to request is the smallest distinction a receiver can
actually use, with the original goal still attached.
