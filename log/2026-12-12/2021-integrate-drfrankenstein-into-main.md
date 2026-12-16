## 2026-12-12 20:21 — Integrate DrFrankenstein into main

Integrator pass, owner's go-ahead ("Now you can integrate dr Frankenstein", 20:20). Source: `codex/drfrankenstein-volumes` at 58015b4 (4 commits: shelves by capability, build/verify/run/native, relay scaling probes, relay→fly adapter, typed mixed board lowered to one native library), merged onto main 4f954b9 with no conflicts. Branch `claude/project-thread-h4t58b`.

**Fix.** `volumes/shelves.py` sorted `library/parts/*.json` by `Path`, which compares case-insensitively on Windows and case-sensitively on Linux, so the Windows-built snapshot `docs/catalog/frankenstein/shelves.js` failed `volumes.test_shelves` on Linux (`fsum_free_s1` vs `fsum_L1H3_s1`). Now sorted by file name string, same order on both; snapshot rebuilt (only record order changes). Added `python -m unittest volumes.test_shelves` to `.github/workflows/volumes.yml` so CI catches this.

**Re-run on Linux (CPU, Python 3.11, g++):** fixed-input replay only, one checkpoint per part, no training, no live body, no density test.
- unittest test_artifacts + test_tensor_ir + test_mixed: OK; test_shelves 4/4 after the fix (1 failure before); `check_engine.py` OK.
- `volumes.drf` latch: 12 exact checks over 18 ticks. relay: verify max error 2.78e-17, native 1.11e-16 with reset. fly: 1.67e-16, native 1.11e-16. mixed relay→fly: 1.39e-16, native 1.11e-16.
- Main's own quickstart (`python -m volumes build/verify` latch and fly-frozen) still passes on the merged tree.
- Catalog page `docs/catalog/frankenstein/` renders offline in Chromium with 324 checkpoints, 93 ready, no console errors.

**Odd / left open.** Two compiler entry points now coexist: `python -m volumes` (main, quickstart workflow) and `python -m volumes.drf` (this branch, volumes workflow), with separate artifact formats. Filed as tech debt rather than merged blindly. Codex was still pushing to the branch during this pass; later commits need their own PR.

Next: Sphero tap-and-thump hearing school, using the shelves to find candidate parts and `volumes.drf native` for the BOLT host.
