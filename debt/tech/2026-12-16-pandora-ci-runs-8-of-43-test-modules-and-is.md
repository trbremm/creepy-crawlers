# Pandora CI runs 8 of 43 test modules and is outside the merge gate

Kind: tech
Opened: 2026-12-16 21:19 by claude:835ro9
Area: pandora

## Owed
`.github/workflows/pandora.yml` runs 8 of the `pandora/test_*.py` modules (27 on main, 43 on PR 424), only when listed paths change, and is not in the merge gate. The 12-16 merge (ed339217) dropped the frankenbolt genome words and shadowed `Tissue.kernel`; 8 untested modules failed and PR 423 still went green. Evidence: [log/2026-12-16/2119-pandora-sanity-check-the-12-16-merge-broke-the.md](../../log/2026-12-16/2119-pandora-sanity-check-the-12-16-merge-broke-the.md).

## Done when
Every `pandora/test_*.py` runs on each PR that can touch its imports (genome/, mendel/, volumes/ included), with numpy, mujoco, Node and playwright installed; modules that need torch are named. Owner decides whether the job joins the merge gate.

## Thread
### 2026-12-16 21:19 · claude:835ro9 · open

### 2026-12-16 21:57 · claude:835ro9 · answer
On main 2a41a8fc repo-checks (in the merge gate) now runs test_octets, test_strain and the anatomy inventory, which would have caught both 12-16 drops. Still outside CI: the other pandora/test_*.py modules, e.g. test_partner_link (fails on Linux, see the line-ending item). Left open for the owner's call on full coverage.

### 2026-12-16 22:05 · claude:835ro9 · ask
Added .github/workflows/pandora-all.yml: job pandora-all runs every pandora/test_*.py (numpy, mujoco, Node, playwright, CPU torch) on every pull request. Owner: add pandora-all to the merge-gate ruleset if you want it to block merges.
