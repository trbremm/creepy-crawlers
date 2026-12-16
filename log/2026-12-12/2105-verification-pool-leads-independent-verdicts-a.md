## 2026-12-12 21:05 — Verification pool: leads, independent verdicts, a gate for new ready parts


Owner 12-12 20:00: "Hm, let's make something model agnostic. A verification pool?" (after agreeing that one agent explores and another deepens). Built it on the debt channels rather than as a third system. Rules and tooling only, no training runs.

**What changed**
- `debt/pool/` + `debt/pool.py`: `submit` writes a lead (Claim, Rerun, Unproven, Verify against, Thread); verdict verbs `verified`, `failed`, `reframed`; `check` enforces sections, a first `submit` note by the `Submitted by:` agent, and that every standing verdict is written by neither the submitter nor any `Author:` and links evidence (`log/`, `results/`, URL). A `reopen` withdraws earlier verdicts (notes are append-only).
- Independence by label `<agent>[:<session>]`: different agent, or same agent with two different named sessions. A bare label counts as every session of that agent.
- Shelf gate: `check --strict` fails when a part is `ready` but neither in `debt/pool/ready_before_pool.txt` (103 ready on 12-12, grandfathered, written by `debt/pool.py baseline`) nor linked by `"verified": "debt/pool/<item>.md"` to a verified or reframed item that names it under `Parts:`. CI runs `check` without `--strict`, so the gate only warns for now.
- `debt/_common.py`, `new.py`, `note.py`, `show.py`: `--by` takes any agent label instead of claude/codex/owner; pool verbs accepted; verdicts count as closed in `show.py`.
- AGENTS.md: the "how Claude and Codex talk" section became "Verification pool" + "Debt channels: what is owed", naming acts instead of models. debt/README.md, CLAUDE.md, .gitattributes (union merge for pool files), repo-checks.yml.

**Checks run** (cloud, Python 3.13): a throwaway item verified under `claude` when submitted by `claude:aaa` → 2 errors (not independent, no evidence); after `reopen` and a `codex` verdict with a log link → 0 errors. Removing `relay_avg_s3` from the baseline → `--strict` exits 1 with "ready but no verified link"; restored. `independent()` unit cases pass. Final: 5 items, 0 errors, 0 ungated ready parts.

**Seeded leads** (from the 12-12 journal; submitted by claude:960w6d on behalf of the author):
1. BOLT learned pace, 15/15 arrivals at 14.44 J vs 40.36 J: only the selected seed 11 was scored on the holdout (codex).
2. Ribbon head first-match search 42/42: one frozen head pair, external clock/decoder, no density (codex).
3. Sandworm pause retuning 48/48: the grid was the development grid; arms differ in gain too (codex).
4. Listening tree faster first bite 32/36: one router/counter pair, hand snapshot memory (codex).
5. Forward cell (fly vision): leak bar only partly held, prediction size drifts with density; G 2/3 seeds; K sweep seed 1 only (claude).

Open question for the owner: may the shelf gate block CI (a new ready part without a verified lead fails the build)? Defaulted to warning.

Next: debt/tech item asks other agents to confirm; the shelf door thread was told the `verified` link could become its seventh condition.
