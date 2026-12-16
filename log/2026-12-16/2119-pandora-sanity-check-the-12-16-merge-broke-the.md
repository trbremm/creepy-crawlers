## 2026-12-16 21:19 — Pandora sanity check: the 12-16 merge broke the T1 genome chain and CI did not see it


Owner asked (thread "Sanity-check Pandora's infrastructure"): "do a sanity
check in pandora's infrastructure, let's help astra with what you are good
at". Claude's part is depth: run everything, trace each failure to its
cause, check the claims that rest on replay and restart. No code in the
brain or the live loop was changed.

Lookup: L38 (CRLF and machine-dependent hashes) applies directly to
finding 3 below; nothing on the shelf covers merge audits.

## What was run

Linux container, Python 3.13, numpy, mujoco 3.3.7, Node 22, no torch, no
Python playwright, no local Qwen model (so every LLM is off).

- `python -B -S -m pandora doctor`, `coverage`: fine.
- The 8 test modules CI runs (`.github/workflows/pandora.yml`): 39 tests, all OK.
- Every `pandora/test_*.py`, one process each, on `main` (50352ac6) and on
  the head of open PR 424 (`codex/research-principles-20261216`, 22ee19ba).

| | main 50352ac6 | PR 424 head |
|---|---|---|
| test modules | 27 | 43 |
| pass | 18 | 37 |
| fail from a real fault | 7 (octets, pressure, shadow, deck: genome words; strain, receiver, tuning, plastic_port: tissue runtime) + anatomy | anatomy, partner_link |
| fail from a missing package here | remote, deck browser (playwright), somatic_buds (torch) | remote, deck, pair_control (playwright), somatic_buds (torch) |

## Findings

1. **The 12-16 merge (ed339217, "preserving both lab histories") dropped
   one side in at least two foundations.** Merge base b5bdef0b; 3,516
   files changed on both sides, 276 took main's copy whole and 3,146 the
   research copy whole.
   - `genome/words.json` took main's copy and lost the 9 `frankenbolt`
     words. `mendel/frankenbolt.write()` then raises "Invalid inherited
     words", and every T1 genome that inherits from it fails to grow:
     frankenbolt → curious → whole → rings → seams → resistance →
     critical_stream → effort. On main, no T1 brain can be grown.
   - `volumes/portable.py` took main's copy, which sets `self.kernel` to a
     string; `volumes/material.Tissue` (research side) has a `kernel()`
     method, now shadowed: `TypeError: 'str' object is not callable` in
     every Tissue.
   - PR 424 already fixes both (words restored, `spatial_kernel`). With it,
     those 8 modules pass. Other dropped hunks remain to be checked
     (`volumes/mixed_board.py`, `native_board.py`, `engine.py`,
     `artifacts.py`, `volumes/__main__.py` differ from the research copy by
     70-200 lines each); their tests did not fail here, so they may be
     intended.
2. **CI could not see it.** The Pandora workflow runs 8 of 27 test modules
   (8 of 43 on PR 424), is path-filtered, and is not in the merge gate.
   PR 423 went green with the genome chain broken.
3. **Brain identities hash working-tree bytes, so they depend on line
   endings.** `pandora/yang.identity()` (via `roam.signature()`) hashes
   `read_bytes()` of five source files. On an LF checkout it gives
   08559320…, which is not `HOST` (498ee0b2…), so `test_partner_link`
   fails on Linux. Converting those five files to CRLF gives exactly
   `HOST`. Yang's saved memory would be refused as incompatible on any LF
   checkout (CI, a cloud session) and accepted on the owner's Windows
   working tree. Same pattern in `pipeline.sources()` and 20 other
   `read_bytes()).hexdigest()` sites. This is L38 again.
4. **`python -m pandora verify frankenbolt-roam` fails on a clean
   checkout** ("incompatible memory"), with LF or CRLF. The grown board
   equals `frankenbolt-roam/board.json` exactly, so the stored `brain`
   signature a0b70f14… must come from source files that differ from the
   only committed versions (each has one revision, the bulk import of
   12-16). The documented restart replay ("All 87 recorded intents match")
   cannot be rechecked from the repository.
5. **`biped/results/pandora_growth_0{1,2}` cannot be verified**: the
   folders hold `plan.json` and `request.json` but no `review.json`.
6. **Pandora's anatomy registry covers few of its own files.**
   `test_anatomy.test_inventory` fails: 253 of the scripts and pages in
   `pandora/` belong to no organ (all of T1, horizon, aster, prism, yang,
   voice, roam, pipeline). Step I of the pipeline ("inspect the shelf")
   cannot find them through Pandora.
7. **LLMs stay out of the live loop.** No module on the live path (roam,
   T1 control, rings, Yang/Spark, voice) imports the hive or the dish;
   `octet_roll` and `repeated_tissue` audit-hook against those imports.
   Only offline intake (`pipeline`, `first_want`, `light_lab`, `creature`)
   calls `hive.consult`, as PIPELINE.md allows. `pandora grow` therefore
   cannot run here at all (no model file), which is expected.

## Left for the next worker

Debt items opened for 2, 3, 4, 5 and 6 (tech). Lessons L224 (merge audit)
and L215 (hash normalized text, not working-tree bytes). Not fixed here:
the identity constants live with the real robot's saved memory, so a
change to the hash must migrate `.yang/memory.json` and is Astra's call.

## Update after PR 430 (main 2a41a8fc)

Codex's consolidation PR 430 merged while this PR waited. Rerun of all 45
`pandora/test_*.py` modules on main merged into this branch: every module
passes except `test_partner_link` (finding 3, line endings, still open)
and 4 modules that need playwright or torch (not installed here). So
findings 1 and 6 are fixed on main (genome words, `spatial_kernel`,
anatomy inventory). Findings 2 (CI scope), 3, 4 and 5 stand.

## Changes after "change what you can" (owner, 22:00)

- `.gitattributes`: `eol=crlf` for the five sources `roam.signature()`
  hashes as bytes (`volumes/curious.mjs`, `docs/frankenbolt/tissue.mjs`,
  `pandora/rings.mjs`, `pandora/curious.mjs`, `docs/memory/engine.js`).
  Every checkout now hashes what the recorded Yang versions were signed
  with. No constant and no saved memory changed. `test_partner_link` passes
  on Linux.
- `pandora/test_pair_control.py`: Edge channel only on Windows; elsewhere
  plain Chromium.
- `.github/workflows/pandora-all.yml`: job `pandora-all` runs every
  `pandora/test_*.py` in its own process on every pull request (not gating).
- Correction to finding 5: `pandora_growth_02` is complete and `_01` is the
  rejected first answer, kept partial on purpose. I had checked `_01`. The
  real gap: `pandora verify` hashes the Qwen weights, so the replay cannot
  run without them, even though it makes no model call.

Rerun on this branch (main 2a41a8fc merged), every module in its own
process, playwright pointed at the local Chromium: 44 of 45 modules pass;
`test_somatic_buds` needs torch (not installed here; CI installs it).
Repo-checks commands, toy replays (`frankenbolt-dents/check_toy.mjs`,
`volumes.toys check`, heading law), genome check and the pool check all pass.
`pandora verify frankenbolt-roam` still fails (finding 4 stands).
