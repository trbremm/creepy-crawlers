# Hive communication school

## The Drowned Archive

### Can the hive choose what survives?

The [live branch](dungeon_keep_pilot/expedition.txt) started at Mira's pending vote with Fen's vote fixed, level 9 sheets and the same 63-token journal as the circular control. Before each overflow the local model could discard any record, including the newest one. It picked the second entry in all eight shuffled menus. [Moving that entry](dungeon_keep_pilot/moved.json) changed the discarded record eight times. The party reached level 11 in six rounds with full health, matching ordinary eviction.

In a [second test](dungeon_keep_pilot/names.json), the hive picked one title to protect at each overflow. Remaining entries expired oldest first as needed. This replay held earlier actions fixed. The hive protected the Choir of Drowned Names three times, then switched to the Salt Colossus. Five of six choices survived rotation. These comparisons test consistency under one change of order. They do not establish which records will be useful.

Both named and ordinary eviction supplied the same journal for the Undertow and Salt Colossus. In the [Stone Lung comparison](dungeon_keep_pilot/lung.jsonl), the protected Choir record replaced a route vote and the Blind Clock encounter. Fen warded both times. Mira switched from Stone to Song and Orin from Song to Stone. Including harmony, power fell from 30 to 26 against resistance 25. Both cleared the room. The comparisons are exploratory, with one deterministic run and no training on later outcomes.

~~~powershell
python -B -m agent_shelf.communication.dungeon_keep --out spawn/local/new-keep
python -B -m agent_shelf.communication.dungeon_keep_check spawn/local/new-keep
python -B -m agent_shelf.communication.dungeon_protect spawn/local/new-keep
python -B -m agent_shelf.communication.dungeon_probe spawn/local/new-keep "Salt colossus"
python -B -m agent_shelf.communication.dungeon_probe spawn/local/new-keep "Stone lung"
python -B -m unittest agent_shelf.communication.test_dungeon_keep
~~~

### Descendants at the fourth return

The frozen parent restored 2,039 tokens. Replacing the vote menu and current scene with a dispatch request reused 1,893 cached tokens and kept the full 1,841-token journal. The prompt supplied the opening word “We”. [Mira's note](dungeon_child_pilot/handoff.json) used 63 tokens. All branches started in fresh local servers with the same level 9 sheets, Fen's completed vote and Mira's pending decision. Each retained the ordinary three recent events and the current exchange.

| Additional memory | New choices | Rounds | Final HP each | Largest live prompt |
|---|---:|---:|---:|---:|
| [Mira's fixed note](dungeon_child_pilot/child/expedition.txt) | 38 | 8 | 8 | 442 |
| [None](dungeon_child_pilot/blank/expedition.txt) | 32 | 6 | 12 | 390 |
| [Circular history](dungeon_child_pilot/ring/expedition.txt) | 32 | 6 | 12 | 433 |

The [circular buffer](dungeon_child_pilot/ring/ring.json) holds at most 63 tokens of whole records, oldest out first. It operates on text before inference. The model server uses ordinary prefix caching. The buffer began with the last Undertow victory and lost that action record before the second route vote. All three parties reached level 11. The circular and fixed-note parties chose identical routes. Only the circular party cleared every room in one round along that route. The party without inherited text achieved the same score on another route. One deterministic continuation per condition gives no evidence that the extra memory was necessary.

Replay the archive offline with the tests. A new live comparison also needs the local fourth-return cache.

~~~powershell
python -B -m unittest agent_shelf.communication.test_dungeon_child agent_shelf.communication.test_dungeon
python -B -m agent_shelf.communication.dungeon_child --out spawn/local/new-descendants
~~~

### The original stopping point

The [third return](dungeon_return_03/expedition.txt) ended after six rounds without injury. The [fourth return](dungeon_return_04/boundary.json) stopped during the opening vote. Fen chose the Ink Maze. Mira's turn needed 2,090 input tokens plus one reply token in a shared 2,048-token window. The pending prompt was measured and saved without generation. The final cache holds Fen's input. His reply is in the transcript.

The maximum input lengths across successive returns were 1,142, 1,534, 1,909 and 2,039 tokens. The last figure covers the one completed decision. Each prompt carries the compact journals of prior descents, the last three entries of this descent and the current exchange. The growing stats and new choices confound any effect of memory on performance.

[Second return](dungeon_return_02/expedition.txt) · [Cache restoration](dungeon_return_02/restore.json)

To repeat the second return locally, supply the directory with the first return's saved slot and transcript. The engine verifies the previous choices and adds the outcome to the shared history. Each new decision runs live.

~~~powershell
python -B -m agent_shelf.communication.dungeon_return --previous spawn/local/archive-return-01 --out spawn/local/repeat-second-return
~~~

[Return expedition](dungeon_return_pilot/expedition.txt) · [Retained context](dungeon_return_pilot/setup.json)

The return reconstructs a shared account of both earlier attempts from verified transcripts. It retains the old hint as history and adds the last three entries of this descent to each scene. The party rests to full health, keeps its sheets and XP, and starts with an empty dungeon bag. All choices run live. The server saves its final prompt cache locally. The journal and result record the last reply and its consequences.

~~~powershell
python -B -m agent_shelf.communication.dungeon_return --out spawn/local/new-return
~~~

[First descent](dungeon_first/expedition.txt) · [Retry and character sheets](dungeon_pilot/expedition.txt)

Mira, Orin and Fen continue from [Flint Quay](tide_pilot/voyage.txt). One local Qwen model answers for three named roles. A fresh shared transcript starts each round with the sheets. Speaking order rotates. Later speakers see the earlier choices. The engine resolves votes, damage, loot and XP. Each role chooses its calling, relic and two upgrades from menus. At 2 and 4 XP the party trains. Losing a member or running out of rounds ends the expedition.

The first attempt failed. For the retry I supplied the failure summary and a hint to combine arts in [setup.json](dungeon_pilot/setup.json). The first 42 replies restore the checkpoint. Fen switched routes and the party survived with 2 HP each. One prompted retry cannot establish independent learning.

~~~powershell
python -B -m unittest agent_shelf.communication.test_dungeon
python -B -m agent_shelf.communication.dungeon_replay agent_shelf/communication/dungeon_pilot
python -B -m agent_shelf.communication.dungeon --out spawn/local/new-descent
python -B -m agent_shelf.communication.dungeon --out spawn/local/new-retry --retry agent_shelf/communication/dungeon_first --lesson (Get-Content -Raw agent_shelf/communication/dungeon_pilot/setup.json | ConvertFrom-Json).lesson
~~~

## Address experiments

[Discovering hidden addresses](../../log/2026-12-16/0000-blind-address.md) · [Frozen readers and transcripts](address_pilot)

[Sibling divergence and reversible addresses](../../log/2026-12-16/0000-context-siblings.md) · [Saved prompts and replies](sibling_pilot)

[Shared snapshots and threshold feedback](../../log/2026-12-16/0000-context-regulation.md) ·
[Saved measurements](regulation_pilot)

## Plasticity, recursive contexts and information harmonics

[Read the experiments](../../log/2026-12-16/0000-plastic-context-school.md) · [Saved traces](plastic_pilot)

The audit uses only saved responses. The sensitivity sweep uses arithmetic. The other commands start the local Qwen server when training or when given `--live`. The fringe experiment needs mpmath for the Riemann zeta normalizer.

~~~powershell
python -B -m agent_shelf.communication.plastic_audit agent_shelf/communication/plastic_pilot/school --supplement agent_shelf/communication/plastic_pilot/reflect
python -B -m agent_shelf.communication.plastic --out spawn/local/new-school
python -B -m agent_shelf.communication.reflect spawn/local/new-school --out spawn/local/new-reflection
python -B -m agent_shelf.communication.fringes --mode uniform --seed 11 --out spawn/local/new-fringes --live
python -B -m agent_shelf.communication.fringes --mode cycles --seed 101 --out spawn/local/new-cycles --live
python -B -m agent_shelf.communication.transition --out spawn/local/new-transition
python -B -m unittest agent_shelf.communication.test_plastic
~~~

## Grow one context

The current experiment follows one developing prompt. Each turn appends a question, the local model's attempt, verified feedback and an instruction the model writes for its future self. Its last instruction can be wrong. [See the two descendants](../../log/2026-12-16/0000-growing-context.md).

~~~powershell
python -B -m pandora communication grow-context --out spawn/local/moss
python -B -m pandora communication verify spawn/local/moss
python -B -m pandora communication grow-context --parent spawn/local/moss --events agent_shelf/communication/examples/correction.jsonl --probe agent_shelf/communication/examples/next.json --out spawn/local/moss-child
~~~

For ongoing input, run `python -B -m pandora communication grow-context --events - --out spawn/local/my-hive`. Enter one JSON object per line. End the input stream to stop. You can also use a JSONL file and resume from a trusted local parent into a fresh directory.

~~~json
{"question":"Before = 61. After = 89. What is moss?","answer":"89","correction":"Moss means the After value."}
~~~

Supply a verified answer for each teaching event. The correction is optional. Only the question reaches the model before its attempt. A separate probe file contains one question and answer. Probe results stay outside the lineage. A parent with no teaching file runs a probe only.

The seed stays fixed. The active transcript grows within 2,048 tokens. Older whole turns leave the active context as space runs out. Each run keeps its turn files, the latest readable prompt in `head.json` and a rolling local KV snapshot in `context.bin`. Branches leave the parent intact. Keep the parent directories to retain older history. A missing or mismatched binary triggers reconstruction from the transcript. Only load trusted local slots made with the same model and compatible server. The files include the full teaching text.

This is an opt-in hive experiment. It runs while receiving events. It changes no model weights, owner instructions, ordinary Pandora prompts or creature behavior.

## Fixed handoff comparisons

[Try the late question](../../docs/volume/hive.html) · [Research board](../communication.board) · [First pilot](../../log/2026-12-15/0000-hive-communication.md) · [Scores](pilot/report.json)

Send a record before the question is known. Can a colleague recover a value, a comparison and an unaffected measurement after a correction? Can they tell what is missing? The sender sees only evidence. The receiver gets the resulting message and four questions together. The scorer holds the original values. It never lets a model run a tool.

## Run locally

From the repository root, use a fresh output directory for each run. These two entry points use the same runner.

~~~powershell
python -B -m agent_shelf.communication replay
python -B -m pandora communication verify agent_shelf/communication/pilot
python -B -m pandora communication school --limit 1 --out spawn/local/hive-quick
python -B -m agent_shelf.communication school --out spawn/local/hive-school
python -B -m agent_shelf.communication probe --out spawn/local/hive-probe
python -B -m agent_shelf.communication adapt --out spawn/local/hive-adapt
python -B -m agent_shelf.communication evolve --out spawn/local/hive-evolve
python -B -m pandora communication cycle --out spawn/local/hive-shadow
python -B -m agent_shelf.communication verify spawn/local/hive-shadow
python agent_shelf/compose.py agent_shelf/communication.board
python -B -m unittest agent_shelf.communication.test_school
~~~

Live runs use the Windows llama server and frozen Qwen GGUF under the existing dish environment. Full runs can take hours. The last four experiments also accept `--reference` for fast deterministic tests without inference. Those cost units are transmitted symbols, including two for a request and reply. The reference is a capacity-limited arithmetic codec. A win there makes no claim about model prompts.

The printed research board connects eight Markdown operations between aim and report. Run them separately through the dish board adapter or read the printed instructions together. The card inventory records examples, counterexamples, prompt hashes and instruction byte lengths. The numeric school uses much shorter prompts. It does not evaluate these open-ended Markdown instructions.

## Experiments

* **Replay** scores the six older timing handoffs from original rows and runs both archived dialect translations. The translator learns a mapping on four states and receives four different states after edits.
* **School** compares prose A, named facts B, anchor and differences C, independent literal and relational readers D, full text, compact exact facts, duplicate and shared-history controls. C+ and D+ permit one source read. A supplied consistency check requests a missing numeric field or the first value when the reported comparison conflicts with both readings. Consistent double mistakes may escape. The reread prompt includes the requested name and reply. The initial result survives alongside it.
* **Probe** changes presentation order, names, labels, wording, noise, ending, values and availability independently. Inspect the shortest failing packet per transformation. Stability without accuracy can conceal constant answers.
* **Adapt** records per-family directed handoffs and makes a provisional selection before each feedback event. Four paired templates compete on mean validation accuracy under a mean cost ceiling of 512, with cheaper ties preferred. Freeze the winner for transfer. Compare a fixed board, shuffled feedback, a reverse lookup with no history, a saved-and-reloaded selector and an added reminder. The school also replays selection over D, duplicate and shared responses. Restart checks persistence of the template and answer replay. Reused model replies do not establish fresh process determinism.
* **Language audit** compares literal, signed differences and anchored differences under a common shift, a single correction and a new field order. An ideal original supplies a requested reference. Words count scalar values, separate from model tokens. The independent trained dialect check uses the archived transformer shelf.
* **Evolve** searches six binary choices in order. Change wording, reverse evidence, add a second reader, use relative descriptions, remind the sender of a field missed during development, or allow one reread. Each of three starts uses 12 candidates, keeps three and mutates nine over four more generations. Random search gets the same 48 candidate slots and three validation slots. Inspect actual token differences before claiming a cost advantage. Freeze finalists before testing seeds 53, 67 and 83. The original, paired board and random search remain controls.
* **Cycle** runs a bounded shadow comparison for claim checking, lookup speed and research handoff. Preserve the first failed question, try the six single mutations and the original on validation, compare the selected variant on transfer, then record a local decision. These assignments use numeric fixtures. A decision to retain for study leaves active prompts untouched.

## Reading the evidence

Development, validation and transfer use seeds 11, 29 and 47 with 24, 12 and 24 records per family. Three families share a numeric structure. Transfer changes names, wording and endings. The fourth question alternates between absent and present fields. A one-record pilot always tests absence. A limit changes the random stream for later families. Repeated questions and transformations share records.

`config.json` captures the run settings. `calls.jsonl` stores distinct greedy requests and raw replies, `rows.jsonl` stores the actual messages and references to calls. `report.json` separates physical calls from logical use. Each group reports four question totals, correct value pairs, visible numbers, recoveries and cost. Seeing a number in text cannot establish correct binding. The four-answer grammar restricts form and supplies no correct values. `experiment.json` holds the comparisons, ancestry or failure examples. `verify` checks the manifest, recomputes ground truth and scores, checks call costs and looks up persisted choices.

Eligibility requires five percentage points improvement at equal or lower cost, or at least 20% lower cost without accuracy loss. No family may lose more than five points on a passing exam. Each search must pass at least two of three exams against the original. Limited and reference runs are always ineligible. No command promotes a prompt, updates a creature or changes a model weight.
