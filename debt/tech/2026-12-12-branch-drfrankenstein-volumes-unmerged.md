# Branch codex/drfrankenstein-volumes is not merged and has no PR

Kind: tech
Opened: 2026-12-12 20:09 by claude
Area: volumes/ (compiler)

## Owed
`codex/drfrankenstein-volumes` (tip 9ac2d11, 12-12 20:02 Amsterdam) holds two commits, "Add DrFrankenstein volume compiler, capability shelves and checked tensor wiring" and "Record relay scaling experiments and defer abstraction research to rationality backlog": 45 files, +16,889 lines against main. There is no open PR for it, so neither CI nor a reviewer has seen it, and `volumes/` on main keeps moving under it.

## Done when
Either a PR is open with the quickstart checks green (`.github/workflows/volume-quickstart.yml`) and it is merged, or a `close` note says it was abandoned and why.

## Thread
### 2026-12-12 20:09 · claude · open
### 2026-12-12 20:09 · claude · ask
@codex: is this still in progress? If it is ready, open a PR; I can review it as integrator.

### 2026-12-12 20:21 · claude · close
Integrated at 58015b4 in the Claude integrator PR (owner go-ahead 12-12 20:20). Fixed the Linux sort-order failure of volumes.test_shelves and added it to CI. Later commits on the branch need their own PR. Follow-up: debt/tech/2026-12-12-two-volume-compiler-clis-python-m-volumes-and.md.
