# Director notebook

[SPAWN](../SPAWN.md) makes the research decisions. This small Python tool records them across sessions. Run from the lab root with Python 3.10+. It never executes a card, opens another repository, claims work or starts a service.

```powershell
python spawn/director.py survey creepy-crawlers --ceiling probe
python spawn/director.py survey creepy-crawlers relation
python spawn/director.py methods creepy-crawlers moire-cells --term downstream
python -B -S -m unittest spawn.test_director
```

Only list projects whose local evidence you may consult together. Survey shows one project's next candidate, alternatives, findings and items needing review. A new project starts empty. Scout its sources before proposing work. Methods returns only explicitly distilled lessons and their provenance. Write a generic transfer sentence without private details. Review it before reuse. Project slugs filter retrieval, they do not enforce security boundaries.

## Borrow a check

~~~powershell
python spawn/director.py lookup creepy-crawlers moire-cells --query "preset override"
python spawn/director.py lookup creepy-crawlers --query "search cost feedback fallback" --source ouroboros --source socrates --source librarian
~~~

The first command asks which control might expose a setting that never reaches the display. The second asks for one suggestion per research line. These lines share the creepy-crawlers notebook. A project slug scopes the search. Each optional source is a finding ID prefix ending at a hyphen boundary. Use the actual prefix, and check returned IDs for missing sources. A source-only match has no vocabulary overlap and may be irrelevant.

Lookup ranks distinct English word matches in IDs and transfer sentences, then related words from a small vocabulary, then ID. It checks hashes for the finding and its question before returning a hit. Ordinary searches skip stale hits and stop after two distinct transfer sentences by default. Exact copies share a slot even across projects or outcomes. The first verified copy supplies the ID and outcome. Use `--limit` to change the count, `methods` for exhaustive literal search, or named sources to retain separate provenance even for identical advice.

Repeat `--query` to read the cards once for several searches. Each query gets its own evidence checks. One query returns a list of hits. Several return a list of lists in argument order, including empty lists. New cards appear on the next invocation.

~~~powershell
python spawn/director.py lookup creepy-crawlers --query "threshold collapse" --query "duplicate votes"
~~~

When the research line is uncertain, keep its result separate from the general search. In [Supernova's replay](../log/2026-12-14/1216-supernova-tests-distinct-suggestions-and.md), a wrong line could displace a useful second suggestion even when the words matched. A missing hit can also mean the original question and the published method use different vocabulary.

The outcome describes the original prediction. Even a refuted prediction can supply a good control. Recheck the relevant original in its own authorized environment before relying on it. Keep the receiving project's test and stopping rule explicit. [SPAWN example](../SPAWN.md#borrow-a-check-when-it-could-change-the-decision)

## Versioned evidence

The Librarian finds a lead. The [Historian](../PROMOTE.md#historian)
checks what the original files said. Start with a notebook lookup, read
the finding and its question under `spawn/local/director/`, then pass the
source addresses from their evidence to the Historian. For example, in
the lab checkout with the Librarian branch available locally, run

~~~powershell
python spawn/director.py lookup creepy-crawlers --query "search cost fallback" --source librarian
python -B -S -m spawn.historian librarian/witness_transfer.json --at 46750489 --finding librarian-rescue-001-result --text
python -B -S -m spawn.historian log/2026-12-14/1117-must-librarian-sacrifice-a-choice-to-learn.md --at 46750489 --text
python -B -S -m spawn.historian ROADMAP.md --before 4c2ed263 --at b5bdef0b --text
~~~

The reader reports the full revision, revision date, literal path and
SHA-256 of stored bytes. Reopen with the full ID. Use `--text` for UTF-8
contents or a two-snapshot diff. Supply `--old-path` with `--before` for
a rename. The comparison assumes no ancestry. A missing path gives
`present: false`. An unavailable revision stops the read.

Use `--repo` for another authorized local Git or Mercurial root with its
client on PATH. The default revision is Git HEAD or Mercurial's working
parent. Use a single changeset ID for Mercurial. Run
`python -B -S -m unittest spawn.test_historian` to check installed clients.

`--finding` always checks the lab notebook, independently of the snapshot.
Omit it when no local card exists. Return changed or missing evidence for
review. Even an unchanged receipt only verifies the receipt bytes. Compare
its target with the pinned log and artifact before reporting a claim.
Keep corrections in a fresh entry linked to the earlier finding.

## Replay Pascal results with Supernova and Singularity

The [joint experiment](../log/2026-12-14/1229-supernova-and-singularity-share-selective.md) pairs Singularity's shared row calculation with Supernova's selective storage. Use a fresh archive name and a new destination directory. Run from the lab root.

~~~powershell
python -B -S -m spawn.pascal_archive pack spawn/local/pascal-demo.zip --profile singularity
python -B -S -m spawn.pascal_archive restore spawn/local/pascal-demo.zip spawn/local/pascal-demo
python -B -S -m unittest spawn.test_pascal_archive
~~~

Keep the ZIP and its trusted `.zip.json` digest manifest together. Pack without a profile to include all Pascal result JSONs. Restore without a selection for all members, or supply filenames or a profile. Restore checks the inventory and hashes the selected bytes before making the destination visible. The manifest checks integrity only when its own provenance is known. The tool leaves live evidence and notebook paths unchanged.

| Profile | Result files for the consumer |
|---|---|
| `singularity` | Eight inputs and reference outputs for tail, natural, phase and wave regeneration |
| `tail` | Isolated response and three natural windows for the independent prefix check |
| `wave` | Switched response and its long natural reference |
| `widths` | Frozen scores for the width checker and fault experiment |

These are result dependencies. Keep the lab code and frozen relay available. The tail checker also needs the 192-tick natural window, which the Singularity pack omits. Recheck profiles when a reader changes.

## Record a question and its result

Write one JSON object per submission. Pipe it to `python spawn/director.py record` on standard input, for example with `Get-Content -Raw -Encoding utf8 question.json | python spawn/director.py record`. These are illustrative cards. Replace the example evidence with the actual files.

```json
{
  "id": "part-check", "project": "creepy-crawlers",
  "question": "Can construction alone demonstrate output influence?",
  "why": "The catalog and call trace disagree.",
  "method": "Hold input fixed and compare listed, built, connected.",
  "prediction": "Only connection changes the sign.",
  "rival": "Unused genes are rejected.",
  "stop": "Three offline ticks or the first rejected case.",
  "decision": "Choose the minimum evidence for the handoff.",
  "cost": "probe", "value": "decides", "ready": true,
  "evidence": ["spawn/check_selection.py", "volumes/robot.py"]
}
```

```json
{
  "id": "part-check-result", "project": "creepy-crawlers", "answers": "part-check",
  "outcome": "supported", "observed": "Only the connected output changed sign.",
  "limits": "One fixed input, offline only.",
  "decision": "Check the consumer before claiming influence.",
  "reopen": "A delayed output could hide an effect at tick zero.",
  "transfer": "Include a constructed but unused control.",
  "evidence": ["spawn/local/selection-001.json"]
}
```

- IDs are globally unique lowercase slugs. Keep each project's notebook within its authorized environment. The local store is `spawn/local/director/`, ignored by Git. It survives sessions in this checkout only. Preserve it in authorized local backups. A new clone starts empty.
- Choose value by the decision at stake. Work that **blocks** an active objective comes first, then a comparison that **decides** a next step, then one that **explores**. Within a class prefer **read**, **probe**, then **study**. ID breaks ties. The director can override this ordering with a stated reason. Readiness is an estimate. Always recheck scope, cost, tools and queue before acting.
- Results can be **supported**, **refuted**, **mixed** or **inconclusive** relative to the prediction. Every answer closes its question. Use a fresh question ID and optional `replaces` pointing to an earlier question to revise a blocked or stale plan. Keep a reason and a replay command with the evidence. Never overwrite an earlier observation.
- Evidence paths are lab-relative files. Use private receipts for outside work, with the original project revision and source addresses. The tool detects edits and missing files using SHA-256. It cannot detect changes behind a receipt. Recheck originals and permissions manually. Changed evidence goes to review and is excluded from reusable methods.
- For the first actual comparison run `python -B -S -m spawn.check_selection`. This compiles three in-memory variants of the same offline board and reads a single output. No actuator connection. See the [prediction and results](../log/2026-12-14/1037-spawn-selects-a-question-and-remembers-the.md).
