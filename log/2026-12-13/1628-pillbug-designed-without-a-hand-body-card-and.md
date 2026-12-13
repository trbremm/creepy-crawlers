## 2026-12-13 16:28 — Pillbug designed without a hand: body card and predictions


Owner (16:27): "RESEARCH: take the pill bug design away from my hands. Start from scratch and try to use the compiler and our best knowledge from the project." Session claude:in2zza, working alone (no sub-agents: manager, coordinator and treasurer are the same agent here).

**Question.** What can the designer (autobrain), the ladder and the lessons design for the pillbug from its body and world, and what still needs a person?

**What was read before this entry, and what was not.** Read: `docs/pillbug/sim.mjs` lines 1-123 (costs, motor, courses, receptors), `terrain.mjs`, `crawler.mjs`, `autobrain/` (README, design.py, schema), LESSONS L120, memory of PR 329's result. Not read: `createPillbug` (sim.mjs from line 124, where the hand brain lives), `board.mjs`, `lamina.mjs`, `pillbug/PLAN.md`, `docs/pillbug/index.html`, the probes. File and function names were seen (scentEye, frozenBoard, whiskerPressure, feelers, loadSense), so the blind is not perfect; the names leak that a scent eye, a frozen board and a load sense exist.

**Lookup.** `python lookup.py pillbug roll curl gait energy`: L120 (a cost the want cannot sense moves the reserve, not the choice; pass up a cause the act cannot erase, from every gait). Reused as a design rule (G8 below). Also carried in from the brief: L72 (a choice needs a ring-wide mean), L80 (oracle first), L97 (shared cord only for slow wants), L61 (range check).

**Body card.** `autobrain/bodies/pillbug.body.json`: 8 senses (scent gradient arrow, scent, cover, contact texture, two feeler tips, four whiskers, own legs, optional load), 3 actions (14 legs, curl, drive), 3 needs (reach the shelter, keep off stones, spend little energy), numbers: beat 16, the five costs from `ENERGY`, trip 2.3 m.

**Stage 1, designer as merged** (`python autobrain/design.py autobrain/bodies/pillbug.body.json --tag .asmerged`): 3 want lines (clock, wave, step: the walking). No line for the shelter (no rule reads an arrow sense), the stones, the gait or arriving. Same pattern as the library bug: the plan rules carry, each new body plan needs sheet rules.

**Stage 2, rules to add, written before reading the hand brain.** Each is meant to be general, not pillbug-shaped:

- G1c: approach + an arrow sense -> turn toward (the arrow already is the bearing).
- G7: keep off + a directional sense with mirror pairs -> turn away from the pressed side, added to the steer with a gain that outvotes it at full pressure.
- G8 (economy, from L120): two gaits for one need plus a cost table -> one `choose` line. Its cue is the sense that reports the cause of the cost difference; a cost with no sense for its cause is listed as blind and gets an oracle test (L80), not a line. The threshold comes from the costs: switch when (rate now - rate other) x distance left > the one-off switching cost.
- G9: a choice with a one-off switching cost gets a `hold` (it would dither at the tipping point otherwise, as PR 329 saw on medium slopes).
- G10: a need with an arrival sense -> stop and open when it fires.
- G11: when a sense further ahead reports the same cause as a body sense (tips, contact), the choice reads the lead sense.

**Predictions (P = about the designed brain, H = about the hand design I have not read).**

- P1. From the costs alone the designed rule is: roll whenever more than 0.47 m of smooth ground is left (0.045 / 0.095), and do not uncurl for gravel, because rolling on gravel (0.17 per m) is still cheaper than walking (0.19) and re-curling costs 0.045. On an all-gravel course it is a toss-up (saving 0.02 x 2.3 = 0.046 against 0.045).
- P2. So the designed pillbug will be a "ball that walks the last half metre". If the hand pillbug uncurls on gravel, the two will differ most on the mixed and gravel arenas, and the energy bill decides who is right. If rolling over gravel has a cost the card does not list (the ball slows, stalls or is knocked off course), the designed one loses there and the miss is "a cost not on the card".
- P3. On hills and Ramp the designed brain never switches gait for the slope (climb is a blind cost; PR 329 found crawling is not cheaper). I expect it to arrive as often as the hand pillbug with load sense off.
- P4. Density (1/2x to 3x) will matter only through the walking board; the designed gait choice has no learned part in it unless the plan can find a chooser on the shelf.
- H1. The hand design has: a scent-following steer, the frozen walking board, a curl reflex driven by ground texture (walk on rough, roll on smooth), whisker steering round stones, feelers that anticipate texture.
- H2. The designer will recover the hand lines for steering, walking and stones, and will have a gait line with a different cue rule. It will miss whatever came from watching the toy (thresholds, timings).
- H3. What will still need a person: the cost numbers, how the ball steers (drive heading from a body-frame arrow), and lowering to a runnable brain (no pillbug template in the compiler).

**What would change my mind.** If the designed rule beats the hand rule on energy at equal arrivals on mixed and gravel, the hand cue (texture) was a habit, not a need. If it loses, the card lacks a cost.

**Budget (treasurer, same agent).** No training planned in the first pass: design is by rule, tests are the existing JS probes (seconds each). Spend on comparison breadth (4 arenas x 4 densities x fresh worlds), not on tuning. Stop when the line-by-line table and the arena table exist.
