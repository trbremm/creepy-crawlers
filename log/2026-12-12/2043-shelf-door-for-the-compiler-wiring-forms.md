## 2026-12-12 20:43 — Shelf door for the compiler wiring forms (director, stage 1)


Director thread "Direct the IR improvements" (owner asked whether to enforce the compiler's wiring forms and how to improve them). Plan: [volumes/PLAN_ir.md](../../volumes/PLAN_ir.md).

**Prediction before counting:** the coordinator guessed "roughly a third of the shelf will fail" a compile-and-replay door, because 93 of 324 parts are marked ready. I expected the compile condition to be the real wall, since the compiler has hand-coded kernels.

**What was run:** `python -m volumes.door` (new) over `library/parts` (metadata only, no weights loaded, no training).

```
Shelf door (ready parts: 93)
  port        87 of 93 pass
  links       36 of 93 pass
  density      5 of 93 pass
  made_of     93 of 93 pass
  no_hand     83 of 93 pass
  compiles     1 of 93 pass
  through the door: 0 of 93
All 324: port 306, links 191, density 6, made_of 324, no_hand 296, compiles 1; through 0.
```

**Result:** worse than the guess. The compiler loads exactly one shelf checkpoint (`relay_avg_s3`, via `volumes/boards/relay.weights.json`); the fly adder it also runs comes from `docs/fly/fly_field.js` and has no shelf record. Density results are recorded for 6 parts (fsum_L1H3 ×3, wave_body_field ×3; legacy keys `bar_density` + `density_test`). A hard gate today would demote all 93 ready parts.

About 50 ready parts are strip cells or chains (23 FPP, 17 FPF, 15 chains), the same family as the relay and the fly adder; one generic strip kernel would bring them into compile reach.

**Code:**
- `volumes/door.py`: six conditions, `--all`, `--part`, `--json`, `--strict` (not used anywhere yet); `board_warnings()` for the parts a descriptor selects.
- `volumes/drf.py`: build prints door warnings to stderr. Artifacts unchanged (mixed artifact byte-identical before and after).
- `.github/workflows/volumes.yml`: runs `volumes.test_door` and prints the door report; does not fail on it.
- `volumes/test_door.py`: 4 tests.

**Odd:** relay_avg_s3's `rule` says "schooled at density 0.5-3x" but no density *results* are recorded, so the door counts density as missing. Schooled-at is not tested-at.

**Next:** Codex asked in `debt/tech/2026-12-12-compiler-wiring-forms-shelf-door-and-generic.md` about the generic strip kernel; density thread asked to write the `density` block; owner decisions D1–D3 in the plan.

### 21:05 update
- Door reads the density thread's blocks (`library/density_status.py --write`). A record counts only if a density other than 1× was tested (true or false); `null` gaps still count as missing. Ready parts are now 103: density 84 of 103 (verdicts: holds 35, holds-1x-3x 30, superseded 18, not-a-cloud 9, 1x-only 8, gap 3).
- `exported_ids()` also reads `volumes/boards/strip/*.weights.json`, the generic strip kernel's exports from "Direct the volume compiler" (50 ready parts per that thread); "compiles" moves once that PR is on main.

### 21:40 update: board gate on
- Owner decision D1 (20:51) applied once its conditions held (density blocks in; strip kernel merged). `python -m volumes.door --boards --strict --match 'strip_*.json'` added to CI job `compiler-replay` (a required check). strip_fly, strip_glue, strip_mixed, strip_relay, strip_stand: all pass (strip_mixed passed only after PR 191 swapped wave_invert_s2, summed, for wave_invert_field_s1; that thread measured a − b RMSE 0.062 vs 0.036, so the averaged inverter is less precise).
- Legacy fly.json, fly-frozen.json, mixed.json fail (fly adder from docs/fly export, no shelf record) and are reported only, until the compiler thread retires them.
- AGENTS.md merge-gate sentence updated to say the board check fails its job.
