# What the IR and the compiler can borrow from the hive and the workflow research

Owner, 2026-12-13 12:06: `RESEARCH: how can the IR and compiler benefit from the llm hive research (and the workflow research)`.
Research thread "Apply hive research to the compiler" (claude). These are recommendations to the two threads that own the code: "Direct the IR improvements" (PLAN_ir.md, ladder format, door) and "Direct the volume compiler" (clash.py, lower.py, boards). Nothing here changes their code or direction; they decide.

**Sources.** "Hive research" = Codex's local-LLM hive: [agent_shelf/DESIGN.md](../agent_shelf/DESIGN.md), [BACKLOG](../agent_shelf/BACKLOG.md), [LEAVES](../agent_shelf/LEAVES.md), [CRITICALITY](../agent_shelf/CRITICALITY.md), `agent_shelf/routing/*`, lessons L45, L46, L50, L55, L56. "Workflow research" = how agents investigate and hand on knowledge: [RESEARCH_MANAGER.md](../RESEARCH_MANAGER.md), [SPECIALIST_COORDINATOR.md](../SPECIALIST_COORDINATOR.md), [BACKLOG "how to split the next surprise"](../BACKLOG.md), LESSONS.md + `lookup.py`, debt channels and the verification pool.

**Where the IR already stands.** The ladder took the hive's lessons into its format within hours: every want line has a clash written before any part is chosen, two paraphrases, shared channels name pairs to keep apart, the sheet says who judged it, CI reruns every clash on any change, and L60 added a merging control. The open question is not whether these rules are written in, but whether they bite.

## One decisive check: how many wrong builds do the clashes catch?

[Log entry with prediction and results](../log/2026-12-13/1208-prediction-how-many-wrong-builds-do-the-fish-s.md). Twelve plausible wrong versions of the fish board (`volumes/held/fish_twowant2.json`), each a kind of error the project has actually made (role swap, missing quarter-turn delay, wrong clock copy, dropped range adapter, sign flip, halved gain), plus one do-nothing control. Run `python results/ir_hive/clash_mutants.py` and `python results/ir_hive/clash_sharper.py`.

- The fish's clash suite rejected **9 of 12**. The control passed, as it should.
- **A joint wired to the wrong clock copy passed** because the bend clash sets the clock to the same value on every joint. Equal inputs never expose a swap: lesson L56, repeated inside the clash tool. The sheet format cannot say otherwise today (`_sits` reads one number per ring).
- **A halved steer gain passed** because the interval [.2, .6] checks the sign, not the size.
- **A joint hearing another joint's vigour passed** everything: the two copies only differ while a change travels down the cord.
- Two sharper rows (a per-joint ramp clock; steer interval ±[.3, .5]) took it to **11 of 12**, as predicted. The last one needs a row that reads arrival time.

Limits: one board, one sheet, mutants and sharper rows both written by me, the sharper rows after seeing the survivors. Development evidence, not a fresh test.

## Recommendations, ranked

M = measured here or in the cited run; I = my inference from the cited evidence.

| # | Change | Owner | Evidence | M/I |
|---|---|---|---|---|
| 1 | **Judge a clash suite by the wrong builds it kills.** Add `python -m volumes.clash --mutants`: generate standard mutants from the board's structure (swap two same-typed inputs, flip each literal gain's sign, halve and double it, set each delay to 0 and ±1, rewire each ring element to its neighbour), report the kill rate per want line, and print survivors as questions to the sheet's author ("this row cannot tell gain 1 from gain ½: does the sentence care?"). Report, never gate, until the owner decides. | compiler | 9/12 → 11/12 above; L56, L60 | M |
| 2 | **Ring situations and expectations per element.** Let a situation give a list (one value per element) and an expectation a per-element interval; stop taking `v[0]`. Default ring probes to distinct values (a ramp or one-hot), never one value on all elements. | IR format, compiler clash.py | wrong clock copy passed; L56 | M |
| 3 | **Say what an interval pins.** Where the sentence implies a size, pin it (or pair two magnitudes with a `differ` row). Where it does not, label the row sign-only, so a survivor is a known open parameter, not a silent pass. | IR | halved gain passed | M (one case) |
| 4 | **Arrival-time rows for chains.** Read the tick at which a step reaches each element (the "time" in "role, direction and time", DESIGN.md table, and PLAN_ir stage 4). | IR + compiler | the one survivor of both suites | I |
| 5 | **Close the sentence-to-sheet step with a blind second reader.** All hive evidence says this is the weak step (right circuit 2 of 4 with the input named; the selector built the misreading 1 of 8; agreement up while correctness fell). Today every sheet is written by the agent who also writes the plan, `judged_by` is "pending", and the two paraphrases are only checked for presence (no tool reads them). Protocol: a reader who has not seen the sheet gets the sentence and each clash's situations without the expected answers and writes the expected direction; it must give the same answer for the "keep" paraphrase and a different one for the "change" paraphrase; score interpretation, situation and executed response separately (DESIGN.md). Disagreements become owner questions. `ladder check` could refuse a `judged_by` equal to the sheet's author, as the verification pool refuses self-verdicts. | IR (already its open item 4; this is the shape) | DESIGN.md, L55, pool rules | I |
| 6 | **Ask the owner questions that split the alternatives.** When a plan keeps alternatives (one cord vs two cords), run both built boards on candidate situations and show the owner the few where they act differently, chosen to halve the remaining readings (CRITICALITY: two answers isolate one of four readings). Prefer the first part that keeps the most readings serviceable while the rest is chosen later (LEAVES, L45). | compiler (search), IR (question format) | LEAVES, CRITICALITY (synthetic) | I |
| 7 | **A pass must keep every pair the unpassed board kept apart.** Run each optimisation pass's lines (keep_apart, differ rows) before and after the pass, and run the range check before any pass. | compiler | CRITICALITY guard kept all prior readings 123/128 vs 118 and 117 without it (synthetic networks); L61 (shared cord hid a range adapter) | M elsewhere, I here |
| 8 | **A `choose` line needs a case where incompatible actions are required.** Before a chooser is planned, its clash must contain two situations whose best actions differ, and the plan should score the best fixed alternative on the same rows. | IR | L50 (per-case best ≤ best fixed rule, 8/12 and 38/46); routing's strongest fixed reader | M elsewhere, I here |
| 9 | **When a lag changes, refit the reader before declaring a lost distinction.** Lowering adds ticks per join (L08); a clash tick written for the reference may land early on the board. | compiler | L46: 29% → 64% after refitting at the new delay | M elsewhere, I here |

### From the workflow research

| # | Change | Evidence | M/I |
|---|---|---|---|
| W1 | **A lesson is adopted when its own counterexample is in CI**, not when the format mentions it. The ladder wrote L56 into the sheet rules, yet the clash tool's ring probes still used equal inputs. Put the mutant that a lesson predicts (here: a swapped ring element) into `test_clash.py`. | the mutation check | M (one case) |
| W2 | **Hand on a pair of situations, not a conclusion.** Gap work orders and messages between the IR and compiler threads should carry the failing case (inputs + allowed state → observation, units, deadline, BACKLOG "how to split the next surprise"), as RESEARCH_MANAGER suggests testing. | BACKLOG, RESEARCH_MANAGER "learn from the organisation" | I |
| W3 | **The lookup reflexes work for this line**: L43, L55, L56, L60, L61 fired on `volumes/ladder/*` edits and were cited in the entries. Keep cues on file paths; give L71 (this result) the same. | log 10:42, 11:38 headers | M |

## What I would not borrow

- **Agreement or self-consistency scores** as a quality measure for sheets or plans (L55: they rose while correctness fell).
- **Replaying a build's own trace** as evidence that the build is right: it rejected all 12 mutants here, but it would equally reject a legitimate alternative (two cords vs one), and it cannot say which behaviour was wanted (L56).
- **A learned or language-model selector inside the compiler.** The hive's selectors inherit the reader's misreading; the compiler should check, and leave choosing to the owner or a judged sheet.
