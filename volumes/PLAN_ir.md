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

## From a sentence to a board: the language ladder (12-13, with "Direct the volume compiler")

Owner (12-13): add layers between a natural-language description of a brain and the wiring files, "a non ambiguous version or one that uses parts efficiently", nesting like parentheses in conversation, and "use lessons from the llm hive research" ([agent_shelf/DESIGN.md](../agent_shelf/DESIGN.md)).

| Layer | Form | Owner of the format | Check into the next layer |
| --- | --- | --- | --- |
| 1. Sentence | the owner's words, kept verbatim in the sheet | owner | a second reader or the owner judges the sheet's clashes |
| 2. Wants sheet | `volumes/ladder/<name>.sheet.json` | IR thread | `python -m volumes.ladder check` |
| 3. Capability plan | `volumes/ladder/<name>.plan.json` | IR thread | ladder check + shelf door per part; range audit (`volumes/ranges.py`) |
| 4. Wiring file | `volumes/boards/*.json` (or `held/`) | compiler thread | board gate; placement-draw count |
| 5. Artifact, native | `python -m volumes build / native` | compiler thread | replay at start and after reset |

**Wants sheet (layer 2): unambiguous, no part names.** One root scope; scopes nest like parentheses, and each nested scope lowers to one module or assembly whose ports are the ones its parent names. Each port declares `role` (sense, need, act, internal), `code` (dip, arrow, whole, ring with `size`, flag), `sign` (what + means), `range` and `tick_ms`; a missing one is an error. Each want line says what it `senses` and `needs`, what it `does` (one word from a fixed vocabulary of functions, `FUNCTIONS` in `volumes/ladder.py`) and what it `acts` on. No conditionals: a choice is a want line whose function is `choose`. Hive lessons written in as rules:
- every line carries its **clash**: the smallest pair of situations where plausible readings act differently, with the expected port, tick and interval, and the reading it rules out. It is written before any part is chosen and kept independent of the wiring, because replaying a build's own trace cannot tell which behaviour was wanted;
- every line carries two **paraphrases**: one that must keep the action and a near neighbour that must change it, since agreement alone rewarded wrong definitions (15→19 agreement while correct fell 15→12);
- every **shared channel** names the pairs of states it must keep apart (a mean merges 01 and 10; one carrier merges steer and vigour);
- the sheet keeps the sentence and says who **judged** its clashes: the sentence-to-sheet step is the unreliable one (the right circuit 2 of 4 times with the input named), so the sheet is the contract.

**Capability plan (layer 3): efficient, and honest about what is not a volume.** Each want line is served by shelf parts or assemblies (job must match the function; density given), geometry or hand-rule ops (a hand rule names the evidence that retires it), or a gap (a work order with port, range and density bar for a school or the verification pool). The plan pins the sheet by SHA-256 of its canonical form. The checker prints a score so two plans for one sheet can be compared: distinct checkpoints, ops, hand rules, gaps, volume share, alternatives, open questions. Alternatives that still fit are kept; where they diverge on a situation the sentence leaves open, that situation is written as a question for the owner, not guessed.

**Clash rows.** `interval` (port in [lo, hi] at a tick, in one case), `differ` (two cases differ by at least `min_gap` at a tick: catches a reading that merges them) and `flip` (x of a port changes sign between two ticks). A situation holds its port values from its tick on (`pulse: true` for one tick); anything not numeric is reported as not runnable, never guessed (`volumes/clash.py`, compiler thread). An interval that only bounds the port's range cannot fail: the fish's first decode clash passed a decoder that read vigour as steer until the cross rows were added.

**How strong a sheet's clashes are** (research thread "Apply hive research to the compiler", 12-13, `volumes/RESEARCH_hive_for_ir.md`, L71): the fish's clashes rejected 9 of 12 plausible wrong builds. Two survivors came from the format, so since 12-13:
- every `interval` says what it `reads`: `sign` (only the side) or `magnitude` (the size too). `ladder check` prints how many read only the sign (fish: 4 of 15, all in the head). carry_steer's band went from sign-only [.2, .6] to magnitude [.3, .55], which a halved steer gain (about .2) fails;
- a row may name one `element` of a ring port (one joint), so a joint wired to the wrong copy cannot hide behind the others;
- `arrive` rows (`element`, `arrive` [t1, t2], `level`, `case`) say when a chain's signal reaches a joint: stage-4 time, which no other row checks.
Per-element situations (a ramp over the joints) and running `element`/`arrive` rows are the compiler's `volumes/clash.py` (asked 12-13); until then `ladder check` accepts them and the runner reports them.

**Second reader (blind).** `written_by` names the sheet's author; `judged_by` is `pending` or someone else (a verdict under the author's label does not count, as in the pool). The reader gets the sentence and each line's situations without the expected answers, writes what each port should do, and then reads the paraphrases: the `keep` paraphrase must get the same answers and the `change` one different answers. Disagreements go to the owner. For a `choose` line the sheet also needs a situation where two incompatible actions are each required (and the best fixed alternative's score, L50); owner questions are picked as the situations where the plan's alternatives behave differently.

**Optimisation passes** (owner 12-13: "the cord will probably belong to optimization pass"). Sharing a channel is not a want: the sheet asks only that each joint hear steer and vigour apart (`carry_steer`, `carry_vigour`, each with a cross case where the other want is on and this one is off). The plan may apply a pass across several lines (`passes`: `share_channel` multiplexes relay lines onto one cord with modulate, carry and demodulate stages); the lines' own clashes are what the pass must still meet, so a pass that merges the wants fails them. Fixture `volumes/ladder/twowant2.*` (8 lines, 1 pass); v1 (`twowant.*`, cord as wants) stays until the lowering moves to v2.

**Preferences** in the sheet (`kind`: preference or experimental condition) are not requirements; the plan keeps the alternatives they choose between, with cost. Owner on the fish's single cord (12-13): an experimental condition, to learn whether sharing a channel is a design tool.

**Lowering gaps.** When the compiler cannot lower a plan line (no kernel for a ring-of-N or 2-slice part, no `max` op), it refuses and writes `[{want, missing: kernel|op, name, why}]` next to the board; `python -m volumes.ladder check <sheet> <plan> --gaps <file>` validates the list and prints one work order per gap. Lowering needs numbers the sentence never says (carrier gain, delays, windows, floors): they go in the want line's `params`, never defaults. Module path plus the want id as node prefix lets the plan be re-derived from the board.

**Still to do.** (1) Done 12-13: `compiler-replay` reruns every line's clashes on the fish board (`python -m volumes.clash`, fails on a failed row) on every PR, so changing one line cannot silently break another. Prose rows (head lines in the fish) are only reported as not runnable until they get a numeric form. (2) Done in v2: flip, differ and cross rows replace the weak range-only clashes. (3) Done: CI round-trips sheet → plan → wiring → re-derived plan on v2 (pass-served lines read back as `pass:<id>`). (4) A second reader judges the fish sheet, blind (procedure above). (5) Done 12-13: the v1 fixtures (cord as want lines) are retired; v2 and the two_cords plan are the fixtures, v1 stays in git history.

**First fixture (v1, retired 12-13 for v2 `twowant2.*`, where the cord is a pass, and `twowant2_two_cords.plan.json`):** the two-want fish (`water/twowant.py`, arm shared_wave): 9 want lines in 4 nested scopes, plan score 5 checkpoints, 10 hand-rule ops, volume share 5 of 15, one alternative (two cords) and one open question (is "one cord" a requirement?). The compiler thread lowers it to `volumes/held/twowant_cord.json` plus named scaffold ops.

## What stays out
- Control flow and conditionals in the wiring. A choice is a trained part (a gate cell), not a feature of the IR.
- Schools and experiments stay free of the IR; it applies at the shelf door.
- The integer wiring sentences stay optional until something other than tests reads them.
- Scaffolds and tensor parts may join boards, but only as parts with a declared `made_of`, so they are visible and countable.
