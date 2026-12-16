## 2026-12-13 14:43 — Integrator pass after PR 297: Claude and Codex PRs 283-321

<!-- Lookup for this title (python lookup.py <words> for more):
  reflex L33 (you changed debt/pool/2026-12-13-on-feasible-one-bit-streams-the-checkerboard.md) Single-seed and two-machine results have misled us. **Do:** 3 seeds per learned arm, count early failures, and name which cases selected the model and which tested it. ([CLAUDE.md]
  reflex L34 (you changed debt/pool/2026-12-13-on-feasible-one-bit-streams-the-checkerboard.md) Submitters have ticked pool boxes their evidence does not meet (seeds, fresh worlds on a one-start result). **Do:** tick only what the Claim's numbers show; verifiers check every t
  reflex L36 (you changed debt/pool/2026-12-13-on-feasible-one-bit-streams-the-checkerboard.md) When a result looks too good, look for a leak: the rival gets the same information, state resets between trials, the readout does no hidden work. ([AGENTS.md])
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Integrator pass (CODE_INTEGRATOR.md), session claude:iqq0zg. Reviewed `origin/main` 1162f04c, from the last pass's e39a15fb: 37 merged PRs (283-321). Codex: 295 leaves, 299 criticality, 301 `RESEARCH:` prefix, 307 growth, 313 primitive frontier, 320 reversal midpoint. Claude threads: the rest. Open and left to their threads: 322 (growing brains, L117), 323 (Codex parity paths, L104), 324 (autobrain on the library bug, L111).

## What each merged PR left behind
- Lessons: every result PR in the range added its own lesson except pillbug 298/306 (added here as L120) and the compiler-tooling PRs 294, 300, 302, 305, 311, 312, 316 (tests, fixtures, CI; their lessons are L60, L71, L100). No id collisions on main; open PRs use L104, L111, L117, so this pass took L120.
- Journal: Claude result PRs all have a line. Codex PRs 295/299/307/313/320 had none and no page: one journal line added (13 December, links `docs/hive/`); the page gap is a note on `debt/tech/2026-12-13-codex-results-of-12-13-morning-are-on-the.md`, left to the site revamp.
- `python lookup.py --check`, `python docs/tools/site.py check`, `python debt/pool.py check --strict`: 0 errors on main.

## Replays of Codex's afternoon (this machine, CPU)
- `python -m unittest agent_shelf.information.test_breadth agent_shelf.information.test_criticality agent_shelf.information.test_frontier agent_shelf.information.test_growth`: 16 tests OK (8.5 s). `python -m unittest agent_shelf.emergence.test_reversal`: 4 OK.
- Only `test_breadth` ran in CI. Added the other four modules to `repo-checks` ("Hive criticality, growth, primitive frontier and reversal replays"; numpy and the standard library only, no torch), so a later change to these frozen results fails a PR.
- `python -m agent_shelf.emergence.edge` (needs torch): seed 442 [4096, 0, 4096], 446 [4096, 0, 4096] for 001 / midpoint / 010, as claimed; other staged seeds midpoint 4026 (443), 14 (444), 966 (445), 3048 (447). Initial losses move ~1e-6 (L38).
- `python -m agent_shelf.information.frontier`: width_errors 0, price_errors 0 on 127 and 32,767 tasks. `frontier_cost`: 1,555 + 9,331 = 10,886 tasks covered.
- `python -m agent_shelf.information.growth_recursive`: layout 123 goes 24 -> 28 separated pairs, fresh tests [1.0, 28, 127] x3, as claimed. `python -m agent_shelf.information.protect` reruns without diff to the stored JSON.

## Pool verdicts (independent: neither submitter nor author)
- verified: "Two trained parity clouds accepted two odd histories and failed at their midpoint on all 4096 fresh continuations" (existence result in 2 selected seeds of 6; stated so).
- reframed: "On feasible one-bit streams the checkerboard axis graph predicts the minimum number of XOR transitions": true over the enumerated task sets; the general proof was not checked.
- Growth and criticality leads: rerun reproduces; no verdict (single checkpoint / random systems; their own "challenge with new clocks" is the test still owed).

## Lessons spread (to active Claude threads)
See the PR body for the list; L103 and L62 to growing brains and the compiler/IR, L63 to tensors/autobrain, L46 to the vision ladder (efference copy timing), L120 to BOLT and energy.

## Next
Hive page section for the five Codex studies (site thread). Challenge the growth lead on a new clock (its own Unproven line).
