# Plan: the compiler's wiring forms, and when they become the rule

Owner's question (12-12): should we start enforcing the IRs in our workflow, and how can they become both more sophisticated and simple and robust? Director thread "Direct the IR improvements". Status: **stage 1 done, stages 2–4 proposed; owner chose D1 (boards gate after stages 2–3), D2 not taken.**

"The IRs" here are the three forms in `volumes/`: the **descriptor** (wiring file: modules, typed ports, links with delays; `boards/*.json`, `examples/*.json`), the **flat schedule** inside an artifact (`program.steps`), and the **integer wiring sentences** (`tensor_ir.py`, `TENSOR_IR.md`).

## What the code does today (read 12-12, main at 798230a)

| Property | Today | Where |
| --- | --- | --- |
| Typed ports | `scalar`, `flag` (exact), `dip64`, `arrow64` (field). Types say shape only, not meaning. | `engine.py`, `field_board.py`, `mixed_board.py` |
| Explicit time | Every link has a delay and an initial value; same-tick cycles are refused; depth is bounded. Part latency is not declared (the relay's `lag: 1` is read only as a sanity check). | `engine.Compiler.link` |
| Refuse, don't guess | Mostly: unknown keys, types, delays and kernels raise. Exceptions: missing delayed initial values default to zero/false. | `engine.keys`, `require` |
| Weight identity | SHA-256 of the exported weights in the artifact; the relay export also pins the checkpoint file's SHA-256. The fly adder comes from `docs/fly/fly_field.js` and is **not on the shelf index**. | `artifacts.digest`, `export_relay.py` |
| Replay test | Build replays a reference at startup and again after reset; native builds re-check. | `artifacts.field_replay` |
| Trained kernels | **Two**, each hand-coded: `shelf_relay` (only `relay_avg_s3` at 1×) and `fly_field_adder`. | `field_board.py`, `portable.py` |
| Density | A board picks one density per kernel. Nothing records which densities the part was shown to work at. | `boards/*.json` |
| Canonical form | Artifact JSON keeps insertion order on purpose (port order is the native ABI). Descriptors have no canonical formatting. | `artifacts.encode` |
| Integer sentences | Cover the two homogeneous boards; read only by tests and the demo. | `tensor_ir.py` |

So the coordinator's sketch was half right. Typed ports, delays on links, replay as the test and weight hashes already exist. What is missing is that **the compiler can load only one of the 324 shelf checkpoints**, ports say nothing about meaning, and no part records its density range.

## The shelf door today (`python -m volumes.door`)

Six conditions a part needs before a board may use it, read from metadata only:

| Condition | Ready parts passing (of 93) | All parts (of 324) |
| --- | --- | --- |
| port recorded | 87 | 306 |
| density-averaged links recorded | 36 | 191 |
| density results recorded | 5 | 6 |
| says what it is made of | 93 | 324 |
| no handwritten scaffold input | 83 | 296 |
| compiler can load it | 1 | 1 |
| **all six** | **0** | **0** |

Turning the door into a gate today would mark every ready part not ready. That is why it starts as a warning.

**Update 12-12 21:20** (after the density blocks and the generic strip kernel, PR from "Direct the volume compiler"): ready parts 103; port 97, averaged links 46, density tested beyond 1× 84, made_of 103, no hand input 93, compiles 72. **Through the door: 35 of 103.** The largest remaining gap is links metadata (51 first misses), owed in `debt/tech/2026-12-12-volume-metadata-does-not-record-density.md`.

## Stages

### 1. See the gap (done in this PR, additive)
- `python -m volumes.door`: the report above, per part with `--part`, machine-readable with `--json`, a future gate with `--strict`.
- `python -m volumes build` prints door warnings for the parts a board selects (stderr; artifacts are byte-identical).
- CI prints the door report on every compiler push. It does not fail.

### 2. Fill the metadata (no retraining; owner decision not needed)
- **Density block** in each part's JSON: `{"tested": {"0.5": false, "1": true, "2": true, "3": true}, "bar": ..., "seeds": ..., "source": ...}`. Filled by the thread "Close the density testing gaps". The door reads it; the compiler warns when a board picks a density outside the passed set.
- **Links** recorded for the 130 silent parts (`debt/tech/2026-12-12-volume-metadata-does-not-record-density.md`).
- **Fly adder on the shelf**: give the exported adder a shelf record (or derive the kernel from its `fly/` checkpoint) so the fly board stops being the one part nobody can check.
- Cost: a few hours of metadata work plus the density runs already planned.

### 3. One generic strip kernel (compiler work; needs Codex's agreement)
- Replace the two hand-coded kernels with one: `{"kernel": "strip", "id": "<shelf id>", "density": d}`. The exporter generalises `export_relay.py` to any `DenseStrip` or `CloudStrip` cell or chain (slots FPF, FPP, chains), pins the checkpoint's SHA-256 and writes a reference trace from the school's own runtime.
- About 50 of the 93 ready parts are strip cells or chains (23 FPP, 17 FPF, 15 chains); plastic rings, tentacle heads and the vision Seer need their own kernels later.
- Port types gain a **code** (`dip`, `arrow`, `whole`) read from the part's `port.out_code`; mismatches refuse to build. `dip_x` and `dip_y` stay as the only geometry adapters.
- Cost: 1–2 days, including the native backend. Breaks nothing if the old kernel names stay as aliases until the boards move.

### 4. Time and meaning on ports (compiler work)
- Parts declare **latency** (the `lag` 49 parts already record). The compiler sums link delays and part latencies along every path and loop and prints them per output (extend `schedule_report.py`).
- Ports declare **axis**, **range** (expected arrow length) and **tick** (ms per tick). No defaults: a missing one is a warning in stage 4 and a refusal after stage 5.
- Cost: about a day.

### 5. Make it the rule (owner decisions)
- **D1. Boards may use only parts that pass the door** (CI hard gate on `volumes/boards/`). **Owner chose this (12-12 20:51): the door stays a warning until the density results (stage 2) and the generic kernel (stage 3) land, then CI blocks boards whose parts fail it. Ready flags are not touched.** **On since 12-12 21:40: CI job `compiler-replay` runs `python -m volumes.door --boards --strict --match 'strip_*.json'`; all five strip boards pass. The legacy `fly.json`, `fly-frozen.json` and `mixed.json` (toy-export fly adder, no shelf record) are reported but not gated until the compiler thread retires them.**
- **D2. "Ready" on the shelf means through the door.** Changes the shelf rule for both agents; most of the 93 would drop to experimental until stages 2–3 land.
- **D3. Creature boards live as wiring files.** The mixed relay-into-fly board already does (`boards/mixed.json`); the toys still wire their parts in JavaScript.

## What the toys need (from "Feed toys from compiled research", PR 179, 12-12)
The toys pipeline (`volumes/TOYS.md`, `python -m volumes.toys`) uses field-board-v1 unchanged. Its asks map onto the stages:
1. Weights from shelf checkpoints, not `docs/fly` exports: stage 2 (fly adder on the shelf; compiler thread).
2. Kernels by shelf id: stage 3.
3. **Glue ops on arrows** (gain, rotate by an arrow, clip, take a component) so creature gains and seams leave page code: new, needed for D3. Proposal: allow them as declared geometry adapters beside `dip_x`/`dip_y`, each counted as `geometry` in the board's volume share, with constants written in the wiring file (no defaults). A gain that is really a tuned hand rule then shows up as a number in the board, where the door and the reviewer can see it.
4. Seed × density variants as a build parameter: stage 3 (the part selector already carries density; add seed for shelf ids).
5. Mixed kernels and tick rates: stage 4 (`tick` on ports).

Field names for 3–5 are agreed here before the compiler thread implements them.

## What stays out
- Control flow and conditionals in the wiring. A choice is a trained part (a gate cell), not a feature of the IR.
- Schools and experiments stay free of the IR; it applies at the shelf door.
- The integer wiring sentences stay optional until something other than tests reads them.
- Scaffolds and tensor parts may join boards, but only as parts with a declared `made_of`, so they are visible and countable.
