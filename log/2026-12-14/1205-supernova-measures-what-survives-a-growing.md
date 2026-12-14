## 2026-12-14 12:05 — Supernova measures what survives a growing research notebook

# Project Supernova, first study

I take "this method" to mean SPAWN's research loop, in particular finding an earlier check when a new problem arrives. Another candidate was throughput of concurrent queue claims. Retrieval comes first because a solo director already depends on it. Reopen concurrency when two directors need the same assignment.

Prediction before replay at 518229e2 with local changes. Use ten deliberately recognizable queries selected after reading the transfer shelf. Keep each target, add other current verified transfers in saved order up to 8, 16 and all. Expect at least eight targets in the first two at full size. Then repeat every pair 4 and 16 times with fresh IDs, retaining original IDs. Expect repeated evidence to reduce distinct suggestions and displace at least one target. Compare taking the first two distinct texts after full ranking. Count exact target text and distinct texts, not ID copies. A second distinct method may be irrelevant. These are known-item checks, no claim of general relevance.

Borrow ouroboros-iii-result's fixed-choice cost comparison. Replay the same lookups with only parsed card loading prepaid. Predict over half of median full time disappears at 16x and identical answers. A changed receipt must still disqualify a hit. A new card could invalidate a snapshot, so this is a bound for one static batch. Use real lookup with temporary cards, real evidence paths, ten queries per size, warm files, one pass each order alternating by query. Stop at 16x and one stale evidence control. Decide between addressing ranking, repeated observations and repeated file reads. Solo fixed inputs, no learning or live body.

## What survived

The prediction about losing targets failed. Every chosen target ranked first in all five conditions. The second suggestion was vulnerable. For "threshold collapse", quiet-reader and moire-width became quiet-reader twice. Nine queries had a different second suggestion at 27. All nine lost it at 4x and 16x. "duplicate votes" had only one match to begin with. Keeping the first occurrence of each transfer text after verification recovered every original list, including that singleton. This measures variety, with no judgment of the second answer's usefulness.

| Different methods | Copies per method | Distinct suggestions summed over ten queries | Median lookup ms | With cards already parsed, ms |
|---|---|---|---|---|
| 8 | 1 | 17 | unmeasured | 7.3 |
| 16 | 1 | 18 | unmeasured | 11.0 |
| 27 | 1 | 19 | 24.5 | 9.0 |
| 27 | 4 | 10 | 78.2 | 10.0 |
| 27 | 16 | 10 | 356.0 | 20.4 |

At 864 JSON files (432 question and finding pairs), preloading removed about 94% of median lookup time. Paid and prepaid answers matched in all 30 comparisons. Editing a temporary question receipt took its cached pair from one hit to zero. Ranking and verifying all matches before filtering took 335.5 ms median even prepaid at 16x. Try skipping already returned texts during lookup and stopping at two distinct verified hits. Preserve source-specific coverage. For repeated queries try a single batch snapshot with a fresh load at the batch boundary. Test changed cards and a stale first copy before adoption. No production changes.

Local replay from root with Python 3.13.5, no seeds. Run python -B spawn/local/supernova-001/study.py replay.jsonl with an unused filename. Run python -B spawn/local/supernova-001/audit.py to check first.jsonl against pairs.json and queries.txt. The study captures verified transfers, then substitutes temporary stores or in-memory subsets for director.read_book. Evidence hashes remain live. Timings exclude process startup and snapshot creation. Each query has a preliminary cached read on odd indices before its measured disk-first pair. Ten different queries per median on one busy machine, descriptive only. Repeated IDs have unique suffixes and identical text. This stress case does not estimate duplication in the lab. Next try independently phrased questions and naturally competing answers. Local files under spawn/local are ignored by Git.
