# Designing a brain from senses and actions

Owner's question (2026-12-13, `RESEARCH:`): how can the latest findings on information propagation and the fundamentals of cognition be applied to the compiler, so that it designs a brain by itself from a set of senses and a set of actions?

Thread "Design brains automatically from senses and actions" (claude:e7zbqv). Research only: the compiler code and boards belong to "Direct the volume compiler", the ladder formats (`volumes/PLAN_ir.md`, `volumes/ladder.py`) to "Direct the IR improvements". Nothing in `volumes/` was changed; the asks to those threads are at the end.

## The answer in brief

Most of today's findings can already be written as rules a program applies. A prototype designer (`autobrain/design.py`, about 450 lines, no learning) reads a **body card**: the fish's senses, actions, needs and seven numbers, with no want lines and no part names. From it, it wrote a wants sheet whose **8 want lines and 9 ports match the hand-written fish sheet exactly** in function and wiring. Its capability plan picks the hand design's **two relay cords** over the shared cord, for a stated reason. It inserts the **same range adapters** (gain 1/2 in, 2 out), and the compiler's own lowering of that plan **passes the same 5 runnable clashes** as the hand plans. The 3 head lines stay not runnable, as they are today.

Three things kept it from being autonomous, and they are the missing pieces:

1. **Ports are free text.** Ranked by the door alone, the designer chose `seek_v3_s1` to turn toward food. That part reads two eye intensities, not the bearing arrow, and its sign is the opposite ("s > 0 = turn left"). A stand-in that reads the port code out of the text fixed this. A real one needs codes, signs and ranges declared on every part (stage 4 of `PLAN_ir.md`).
2. **Some numbers come from no rule.** These are the beat, the body's gains, how hard "hurry" is, and how precisely a joint must hear a want. The card has to give them. The one tolerance the designer chose for itself (each joint hears steer within ±25%) is stricter than the hand sheet's band, and it fails the hand-built board, which overshoots by 27% at one joint (.506 against .50). Which band is right is a question for a second reader, not a rule.
3. **The lowering is a fish template.** The parts the door ranks best have no chain or ring exports, so the lowering cannot run them. For 4 lines the designer can only write work orders: "export 12 × relay_avg_s3", and the same for the field clock and the field wave. The test can only run on parts somebody already assembled by hand.

**Main limitation.** The fish is in-sample. Many of the lessons were learned on this fish today, and the hand sheet that the generated one matches was written by the same project. The first step below is a body the rules have not seen.

## The pipeline: senses + actions to a wired brain

The ladder in `volumes/PLAN_ir.md` runs: sentence → wants sheet → capability plan → wiring file → artifact. The designer adds a layer 0 below the sentence and fills layers 2 and 3 by rule:

| Layer | Form | What the designer does | Checked by |
| --- | --- | --- | --- |
| 0. Body card | `autobrain/bodies/<name>.body.json`: senses and actions (code, size, range, sign, where on the body, what moves with what), needs (what, sensed by, approach?, arousal?), body facts (segments, mirror, locomotion), **numbers** no rule derives | written by a person or a body description | (format only) |
| 2. Wants sheet | the ladder's own format | rules G1-G5 make the want lines; templates C1-C5 write each line's clash from the body's mirror and the function | `volumes.ladder check` |
| 3. Capability plan | the ladder's own format | rules P1-P9 choose parts, adapters, passes, and say what stays a hand rule and what retires it | `volumes.ladder check` + door warnings |
| 4. Wiring file | board JSON | the compiler's lowering (today a fish template, `volumes.lower.lower_twowant`) | board gate; `volumes.clash` on every line |
| 5. Artifact | | unchanged | replay at start and after reset |

Each decision goes into a trace: the rule, the lesson it rests on, what it decided, and whether that rests on a measurement here or is carried over (`autobrain/out/fish.report.json`).

## Findings that become design rules

"Measured" means a number in this repository supports the rule in the case it is applied to. "Inferred" means the rule is carried to a case its evidence did not cover. "Built" says whether the prototype applies it.

| # | Rule the designer applies | Lessons | Evidence | Built |
| --- | --- | --- | --- | --- |
| G1 | A need to approach something, plus a ring sense that reports it by direction, makes two lines: **locate** (where is it) and **turn toward** | shelf jobs bearing/steer; L48 oracle first | fish, bug, fly: measured; other bodies inferred | yes |
| G2 | **Arousal** (hurry while sensed) makes a want-level line. The card names the reaction (the owner's "emotional reaction" rule); no rule invents it | CLAUDE.md schools agreement | given | yes |
| G3 / P1 | Undulation over N joints makes a **clock** and a **travelling wave**, one slice per joint: time becomes place. An inverting ring of n slices beats with period 2(n+1), so a 16-tick beat needs n = 7 | L102, L07 | two rings (ring7, libbug clock): measured | yes |
| G4 | A want made at the head and read at N joints becomes one **carry** line per want. Sharing is a plan pass, not a want | L100, L60 | fish: measured | yes |
| P4 | **Nerves vs hormones**: merge wants onto one cord only if each is slower than the cord's window, readers are few, a clock runs beside it, and (owner's rule: fewest hand-written parts) the decoder is a part, not hand ops. Fish: steer's deadline equals the window (at the edge), 12 readers, decoder = 4 hand ops per joint → two cords, shared cord kept as alternative plus one owner question | L97 | capacity 8 wants at 1x-3x: measured; reader limit: inferred | yes |
| P3 | **Range adapters**: if a want's range exceeds the part's schooled range, scale in by 1/⌈range/max⌉ and back out. Fish: steer and vigour reach 1.5, relay schooled on \|x\| ≤ 1 → 1/2 in, 2 out (the hand plan's numbers) | L03, L61 | v 1.0 → .70 without: measured | yes |
| P2 | **Part choice by the door**: no hand-fed parts; ready, averaged links, most densities passed, fewest door misses; must read what its upstream part writes | L24, L25, L44, L05 | door report: measured | yes (port code from free text: stand-in) |
| P5 | **Products** (wave × vigour) are not given to an arrow-port-only part: by symmetry it cannot multiply. They stay a named hand op whose replacement is a part with a second-ripple read-out | L98 | 1.00 miss, 3 seeds: measured | yes |
| P6 | **Choose** only where two needs pull the same actions apart; then a ring-wide mean on even points | L50, L72 | two bodies (L50), rings (L72): measured | yes (fish: no chooser) |
| P7 | **Efference copy** where a sense moves with the body's own action: run an oracle first, add a copy only if the gap is large, sized to under-predict (≤ 0.8) | L80, L101, L54 | fly: measured; fish: inferred | flagged, not added |
| P8 | **Lag budget**: count ticks along each path, compare with the want's deadline. Deadlines scale with the body's time constant (toddler: 20 ms fresh is fine, 60 ms kills 0/48; adult 32/48) | L08, L100, L80 | fish: predicted 12 ticks to the tail, measured 12 | yes |
| P9 | **Oracle first** for every hand-rule line: run the board with the exact rule, then without; school a replacement only where removal costs the body | L80, L09, L20 | biped, bug: measured | listed as procedure |
| C | **Clash templates**: the body's left/right mirror gives the locate/turn pairs; cross rows with the other want on (L60); a distinct value on every ring element (L71); magnitudes, not signs, where a gain matters (L71); deadlines, not windows (L100) | L60, L71, L100, L56 | fish: measured | yes |
| D | **Density**: prefer field parts; link reach must exceed the gap between the sparsest points; settle a read-out before re-schooling | L57, L58, L59, L102 | shelf-wide: measured | ranking only |
| S | **Doubt by surprise**: a sense learned from a teacher trusts it less when its own prediction disagrees (the toddler's soles, 122 vs 102 with no gate) | L70, PR 292 | toddler: measured; elsewhere inferred | not built |

## Demonstration: the fish from its body card

Rerun: `python autobrain/design.py autobrain/bodies/fish.body.json --clash` (about 20 s) and `python autobrain/mutants.py` (counts wrong builds killed; about 20 min).

| Check | Result |
| --- | --- |
| Generated sheet, `ladder check` | 8 want lines, 0 errors |
| Same want lines as the hand sheet (function, senses, acts) | **8 of 8**; ports 9 of 9 (role, code, size, range) |
| Generated plan, `ladder check` | 0 errors, score 5 checkpoints, 8 hand ops, 1 alternative, 1 open question |
| Same as the hand two-cords plan, line by line | 5 of 8. The 3 that differ are seed picks: clock wave_invert_s2 vs s3, bearing_s1 vs s2, steer_s1 vs s2 |
| Same as the hand shared-cord plan | 3 of 8 (it chose two cords; reason in the trace) |
| Without the port-match rule (`--no-port-match`) | turn toward food → `seek_v3_s1`: reads two eyes, opposite sign. Wrong |
| Lowered by the compiler, hand sheet's clashes | **5 pass, 0 fail, 3 not runnable**, the same as the hand two-cords plan (clock on s2 instead of s3 passes) |
| Generated sheet's clashes on the hand two-cords board | 4 pass, 1 fail: carry_steer, band [.30, .50], measured .506 (hand band [.30, .55]) |
| Wrong builds killed (the compiler's 22 standard mutants of the hand two-cords board, 1 refused) | hand sheet **17 of 21**; generated sheet **13 of 21**. The 4 it misses are all on carry_steer, the line whose band already fails the correct board, so it cannot count them. Both miss the same other 4 (clock and wave delays one tick off, a harmless swap of a product's inputs) |
| "Best on the shelf" plan (door ranking without the lowerable filter) | field clock, field wave, relay_avg_s3 cords: 4 compiler work orders, cannot run today |
| Lag rule | predicted 12 ticks from the steer to the tail; the clash measured the tail at tick 12 |

What is measured here is one body, one seed per checkpoint and the compiler's exact replay (no learning, no density sweep). The clash runs are deterministic, so seeds do not apply to them. The density of every chosen part is 1×.

## Out of sample: the library bug (12-13, after PR 321)

The bug walks on 12 legs, sees with two eyes and feels its own legs. The fish rules as merged stopped on it: **0 of 6** hand lines, because the fish's mix rule runs on every body and no rule knows two eyes or legs. With three general sheet rules added (a mirror pair of eyes → turn toward; walking gets a clock and a wave; one step line per leg, right legs through a half turn), it recovered **5 of 6** hand lines with no extra lines (`autobrain/bodies/libbug.hand.json`, written before the run).

The missing line is the **twist** on each leg's swing. The arena's evolutionary search found it; nothing in the body asks for it. The plan-layer rules carried over unchanged. The sheet-layer rules did not: each new body plan needed a rule written after seeing it. The ladder also lacks a `pair` port code and a `step` function. Log: `log/2026-12-13/` entries 1436 and the results entry after it.

## A third body, run live: the pillbug (12-13, thread "Redesign the pillbug through the compiler")

The pillbug walks on 14 legs or curls up and rolls, smells its shelter and pays energy per metre. Its card (`bodies/pillbug.body.json`) was written from the body and world before the hand brain was read. The designer as merged wrote 3 lines (the walking). Six rules in `gaits.py` (an arrow sense turns toward; keep off; **gaits + a cost table make one choose line whose cue is the sense of the cost's cause and whose threshold is arithmetic on the costs**; hold; arrive; lead sense) brought it to 9 lines, 6 of the hand design's 9 by function.

This is the first designed brain run in a live body (`docs/pillbug/designed.mjs`, the toy's "Wants designed" switch):

| | hand pillbug | designed, costs typed | designed, costs measured on the body |
|---|---|---|---|
| arrivals, gravel crossing, motor bill (18 trips) | 18 | **0** | 18 |
| arrivals over 6 arenas x 4 densities (432 trips) | 405 | | 430 (rules), 424 (schooled cells, 3 seeds) |
| stone contacts per trip | 39 | | 46-51 |

Two findings for the designer: a number typed on the card can design a creature that starves, and **the cost table can be measured** by forcing each gait over each ground (`pillbug/cost-probe.mjs`), which removes that number from the person's list. The generated clashes missed the fatal mistake (a gait that ignores the ground passed all rows) until a row per sensed cost cause was added (13 of 15 wrong builds caught). Still a person's: the card, the lowering to running code, and a memory for the keep-off line. Log: `log/2026-12-13/1628-*` (predictions) and `1645-*` (results).

## A small language model reads the ports (12-13, owner: "plug a small llm")

Parts describe their ports in prose, so the designer had a regex stand-in. A local model (Qwen3 1.7B, llama.cpp on the owner's machine, answers held to fixed choices) read the 40 distinct port descriptions on the shelf: input kind, output kind and steer sign, scored against a hand key written before it ran (`autobrain/translate/`).

| reader, on the 32 descriptions not used as examples | in | out | steer sign | all three right |
|---|---|---|---|---|
| text parser (the stand-in) | 14 | 7 | 0 | 0 |
| 1.7B, no examples (prompt A / B) | 7 / 9 | 12 / 18 | 27 / 27 | 2 / 4 |
| 1.7B, 8 examples (prompt A / B) | 26 / 24 | 20 / 24 | 28 / 28 | 17 / 16 |

Inside the designer (`--ports key|<answers.json>:A`), the 8-example answers and the hand key build the same fish and bug plans as the parser, with the same clashes. The no-example answers misread the wave parts' ports, the fish lost its body wave and the compiler refused to build it (L140). So the few-shot model does not hurt here, the zero-shot one does, and on these two bodies the parser was already right where it mattered. Log: `log/2026-12-13/1512-*`.

**Owner's turn (15:08-15:10):** the model to train is not a port reader but the **front door**: plain language in, the compiler's DNA (body card + wants) out. Planned language for the DNA: CUE (typed values with limits, a real checker, JSON out); first test is whether its checker catches the mistakes we already know.

First test of the DNA (`autobrain/dna/schema.cue`, `python autobrain/dna/mutants.py --cue <cue>`): CUE's checker refused **13 of 13** body cards broken one thing at a time, each with a message naming the field. The designer, given the same cards, stopped on 3 and silently wrote a sheet for 10. Three cards that are well-formed but say the wrong thing (flee instead of approach, a slower beat, left and right swapped) pass, as predicted: meaning needs a round trip, not a schema. The schema and the mutants have the same author, so this shows the schema says what was meant, not that it catches mistakes nobody thought of. Log: `log/2026-12-13/1514-*`.

## Starting from the genome (genome-fold, #46; owner 15:46)

The owner's "computational DNA" is genome-fold's genome (`volumes/genome.py`): a recipe the grower turns into a folded pulse ring. Its front door, `gene()`, is a regex for one phrasing.
- **Live beat change** (`autobrain/dna/contact_switch.py`, L141): a ring folded with two contacts changes beat and keeps its single packet if the contact moves while the docking cell holds the packet; random switch moments lose or double it. Log 1548.
- **Front door** (`autobrain/frontdoor/`, L140): a char-level model trained on generated requests got 24-28 of 35 held-out beats (regex 4), but 7-9 of 50 requests per seed became wrong, well-formed genomes ("every 100 ticks" -> 10) that `cue vet -d '#Genome'` and the grower passed. Meaning needs a round trip. Log 1550.

- **A clock that learns a beat** (`autobrain/dna/learn_beat.py`, toy `docs/volume/learnbeat.html`, L141): a timer ring pair measures the gap between two taps; its spark positions, copied through a mirror into a vernier clock's contact latches, make the clock flash at that gap from then on. Every gap 1..p*q on 4 pairs (123/123), every relearn on 2 pairs (544/544), exact replay; no-mirror control wrong almost everywhere. Computation setting geometry with the present engine ops. Log 1635.
- **Noisy taps** (`autobrain/dna/noisy_beat.py`, plain Python, 3 seeds x 1000 trials, rings 7x8 and 9x11, L141): a vote per ring (p+q counters, each ring keeps its own winner) equals a full p*q table (0.98-1.00 after 40 taps) whenever the gap noise has a peak, even with 10% wild taps and jitter wider than the smaller ring; on flat noise no vote beats one tap (about 1/(2w+1)), and only a walking contact (one sub-cell per tap = running median, rate 1/k from ring resolution) or a mean helps; wild taps sink the mean (0.13-0.30). Votes never forget (30 old taps need ~31 new). Toy: "Learn by" and "Shaky hands" on learnbeat.html. Not yet a circuit: the vote needs a ring-wide chooser (L72). Log 1701.
- **The vote as a circuit, behind BOLT's ear** (`autobrain/dna/vote_beat.py`, `bolt_beat.py`, L141): one counter per clock cell plus all-pairs comparisons on each ring (engine ops only) equals the plain vote on 1080/1080 noisy runs, exact replay, single gaps still 123/123. Behind the frozen tap ear (3 seeds, 300 rhythms per sensor): with 50 ms ticks the vote finds nothing (.24 vs last gap .27, gap noise flat at that grain); with 150 ms ticks .84/.78 vs .58/.51 on clean/in-between sensors; the toddler sensor loses 43% of knocks and both fail (~.3), because a doubled gap lands on other cells. Log 1851.
- **The checkerboard costs a clock one bit** (`autobrain/dna/parity.py`, toy `docs/volume/checkerboard.html`, L142): on a square grid with unit links, a circuit that keeps silence silent can only time even gaps (0/42 grown clocks, 0/6000 random circuits; controls 17-93%). One slow link grows every odd beat 5-15 (exact replay) and, on ring and contact, lets the vernier pair cover every beat (0 -> 23/23 pairs). Proposed gene: `lags`. Log 2202.
- **Vernier gene in CUE** (`#VernierGene`): beat, pitches, entries with entries = beat mod pitches and beat <= p*q checked by `cue vet`; the gene carries its own meaning as arithmetic.

## What is missing, ranked by how much autonomy each buys

1. **A body the rules have not seen** (this thread, next). The critters library bug already has hand boards (`volumes/boards/strip_libbug_*`). It has two needs that pull apart (food and danger), so the chooser rule P6 and the nerves-vs-hormones rule meet a second case. If the designer recovers the bug's hand design, the rules generalise. If not, the miss shows which lesson was fish-shaped.
2. **Typed ports on every part** (IR thread, `PLAN_ir.md` stage 4): code, sign, range, tick. Without them the designer either guesses or a person checks every choice. This demo measured the cost: the door alone picked a part with the wrong input and the wrong sign.
3. **Lowering by function, not by creature** (compiler thread). `lower_twowant` hard-codes the fish's scopes. A designer needs one template per `does` (relay chain of N, ring of n, per-joint mix, carry with adapters) and assemblies exported on demand for any strip part at any length. Today 4 door-best choices stop at "export it first".
4. **Numbers the card must carry**, named in the card format: beat, gains, arousal levels, and **tolerance per want** (how precisely each reader must hear it). The one tolerance the designer picked for itself failed the hand board.
5. **Head parts the compiler can load** (bearing and steer run on `library/vision.py:Seer`): until then every seeking creature's first two lines are not runnable.
6. **A second reader for generated clashes**: templates are not judgments (L55). The generated sheet is marked `judged_by: pending`.

## Recommendations to the owning threads (asks, not changes)

- **IR thread:** consider a layer 0 "body card" below the sentence, in the ladder's format family. Add `tolerance` per carried want and port codes and signs on parts (stage 4). The designer's trace shows each place a person had to supply something.
- **Compiler thread:** generic lowering by `does`, and on-demand chain/ring assemblies of any strip part. Work orders from this run: rings of 7 × `wave_invert_field_s1`, chains of 12 × `wave_body_field_H1q_s1` and of 12 × `relay_avg_s3`.

## First step, ranked

1. **Out-of-sample body**: write the library bug's body card, run the designer, and compare it with the bug's hand boards. Cheap (no training), and it answers the biggest uncertainty: whether the rules are general or fish-shaped.
2. **Typed ports** on the ~100 ready parts (metadata only), so the port-match rule stops parsing free text.
3. **Generic lowering**, so a designed brain can be compiled and clashed without a hand template.
