## 2026-12-18 00:09 — Pandora living vocabulary

codex:escher #273 on 293941be

> Let's wire the living vocabulary shelf into the whole Pandora pipeline so every interaction with me or an agent can teach her something new

Lookup had no direct shelf match. Reuse 2347-escher-hive-translation,
L209 normalized spans and reviewed routes in learn.py. Oppenheimer
returned the Librarian ordering log. Use its exact control. Predict
that teaching through agent intake will change a later chat and port
after review and restart, while an unreviewed, absent or wrong-scope
sense will not supply meaning. Cut the shelf to check the original
language path. Keep audit, routes, experiment receipts, blind requests,
and live sensor and motor activity out of language recall.

## Result

Added a shared vocabulary layer around human and agent interaction. Keep
catalog.reply, learned routes, source-hashed hive code, experiment prompts
and motor interfaces unchanged. See pandora/README.md for the coverage
table. Project code and tests were written with Codex assistance. The
language layer uses authored filters, definition patterns, local SQLite
and exact normalized spans. No new training. The user asked for a living
shelf, so counts are automatic, while supplied definitions require review.
A word count supplies evidence of exposure only. The raw local lexicon
and studio still have explicit write APIs. Trusted local use only.

From the branch root set PANDORA_NEEDS_DB to a fresh scratch directory's
needs.sqlite3 and use normal Python with NumPy and Node. Run

    python -B -m unittest pandora.test_pandora pandora.test_learn pandora.test_needs pandora.test_hive pandora.test_vocabulary pandora.test_pipeline
    python -m pandora.check_vocabulary_ui
    python -m pandora.check_vocabulary_hive
    python -m escher.hive_test
    python -m pandora.lexicon_field

46 tests passed. The UI check used Edge and Playwright. The agent proposal
crossed a web review and a fresh terminal session into an agentic check
packet with original wording unchanged. A failed agent had no vote.
Multiple senses remained visible, private and blind markers stayed out,
and the cut matched the raw reply. A failed database still allowed help.
The isolated Escher file replay had zero mean pixel error in software.
The prior two tissue channels survived separately and vanished under split.

Windows local dish, Qwen3 1.7B Q8, temperature zero. In four fresh processes
the fixed question was "What does nembit mean?" The prompt asked for a
definition from the glossary or UNKNOWN. Only the shelf state changed.

| State | Actual answer |
| --- | --- |
| Agent proposal pending | UNKNOWN |
| Approved | a flexible hinge |
| Forgotten and replaced with a second approved meaning | a blue filter |
| Deleted | UNKNOWN |

Also ran the CLI with a temporary shelf and output directory.

    python -m pandora words --source Chomsky hear "dawn sail means a translucent wing"
    python -m pandora words approve 1
    python -m pandora hive log "Measure how light passes through a dawn sail" --out FRESH_FOLDER

This was a synthetic source label. The glossary suffix was recorded.
The plan discussed light intensity before and after the sail but did
not mention a wing. Needs asked for the intensities. This run alone
cannot establish semantic use. The fixed four-way probe shows retrieval
under explicit prompting only. No broad transfer or independent verdict.

Early failures included a local respond name collision with the robot
endpoint, a Windows encoding error, and the -S test flag hiding NumPy.
Using a full environment restore in tests lost an empty Git config value
on Windows. New tests restore only their own variables. Run the existing
pipeline module last as shown or separately on this host. Browser proposals
use textContent. No external monitoring, stored chat transcripts in the
vocabulary layer or automatic execution. Observation can still retain
private words. Marker filtering is not a privacy guarantee. External chats
need explicit forwarding. The advisory hive gets the glossary as data,
so an approved bad definition can still mislead it.
