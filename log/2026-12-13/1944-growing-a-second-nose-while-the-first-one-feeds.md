## 2026-12-13 19:44 — Growing a second nose while the first one feeds


#86 genome-developmental-metamorphosis. Can a juvenile keep feeding as a more capable organ grows, then pass on memory? Stop after a live meals-only selection comparison, controls and playable replay. No trained-part qualification. Manager coordinates. Treasurer supports 3 starts and one diagnostic. Before running, fresh adviser suspects steering bias or indiscriminate attraction, internal adviser suspects leakage through the retained body. Exchange leads to juvenile-only founders and a first-turn test with reversed memory, mirrored odor and both reversals. The old port should still choose the familiar food straight ahead after replacement. Adult from birth tests whether the bridge is necessary when growth is free.

World: one early taste, two contact pellets straight ahead and later two equally strong scents of opposite flavors on opposite sides. Score early and late edible meals only. No credit for replacing. A growing organ receives a resource stream independent of the taste. Predict warm takeover in at least two of three selected lines, positive late gain over juvenile, cold and severed lateral sensors on fresh arrangements, unchanged early feeding and correct old-port probes. Withdraw inheritance if resetting never hurts or changing just memory fails to reverse first steering. Hold early and late positions fixed across siblings. Fitness seeds 11, 29, 47. Freeze before testing 64 fresh geometries crossed with both flavors and both sides per lineage, seed 860099. Record opportunities for selection separately from evidence for an evolved mechanism.

First fit stopped at "Overlapping buds". The inherited step range begins at 0.5 but the existing #66 bud engine rejects distances below 0.55. A rejected birth must leave a live juvenile. Keep that real developmental constraint and allow failure to mature instead of aborting the population or shrinking the range.

Frozen results before diagnosis. All three winning lines took over with memory. Final meals 232,252,254 per 256, cold 116,126,127, no lateral input 0 in each. Birth 226,252,254. Earliest flags enabling all three in winning ancestries at generations 4,2,5 (founder generation 0). All 256 old-port checks per line passed. Save results before modifying the simulator. The compiler verifies the taste interface only. Outside adviser questions whether timing matters. Internal adviser notes that a wrong bite can mask correct navigation. Treasurer funds one matched attachment diagnostic. Predict keeping the juvenile store and routing new sensor output to it at identical maturity ties warm takeover. Compare physical arrival within radius 0.62 before the bite filter and check discordant birth outcomes at the same time. No further fitting.

### A second nose

[Live lab](../../docs/volume/development-lab.html) · [Preview](../../volumes/results/development_lab.png) · [Genomes and lineages](../../volumes/results/development_freeze.json) · [Held-out controls](../../volumes/results/development_test.json) · [Attachment audit](../../volumes/results/development_attachment.json)

Watch line 47 on the first world. The juvenile samples blue at birth and eats at tick 4. A separate central cell and two buds develop while it drifts. On tick 15 the last bud forms and the juvenile's −1 becomes 1 in the adult's different storage code. The decoded taste remains blue. The paired sensors pull the body toward blue, reaching it at tick 30. A cold replacement starts with red and swims the other way. Flip the distant berries during a run to see the next signal change.

[Compiler](../../volumes/development_memory.py) used #73 to verify 16 directional transitions of just the conserved two-state taste port, including overwrite. [JS host](../../volumes/development.cjs) executes the emitted transition and transfer tables. The old register is discarded at takeover. The new port samples a signed scent field at actual bud positions and uses the mean signed response of connected buds, modulated by remembered taste and gain, for transverse motion. The resulting body position changes subsequent sensing. A fixed current advances the animal. The developer supplies a nutrient stream, #66 bud and docking operations, the two-receptor growth template, sensory chemistry, bite rule and switch at maturity. No lookup of the target by the adult. Only the scorer retains the original target after the single sample. Growth consumes supplied nutrients, with no ongoing maintenance penalty.

All 32 founders in each run began with grow, take and copy off. For 16 generations each population met five new geometries crossed with both taste signs and both odor arrangements (20 lives, 40 ticks each). Four elites survived, the rest mutated from the best eight, with random ties. Each switch could flip with probability .16, and each of the five numerical genes could redraw with probability .2. Only correct early and late meals scored. Terminal top genomes were frozen before fresh testing. Controls included random breeding with the same starting populations. The randomly bred controls scored zero late meals. The winning ancestries first combined the three switches at generations 4, 2 and 5, respectively. Final populations contained 20, 22 and 19 such genomes out of 32. The switch operations themselves were available to mutation by design.

| Line | Takeover ticks | Early meals | Later meals | Cold | Born mature | Correct physical arrival after negative taste, warm vs cold |
|---|---|---|---|---|---|---|
| 11 | 12–22 | 256 | 232 | 116 | 226 | 116 vs 0 of 128 |
| 29 | 11–19 | 256 | 252 | 126 | 252 | 126 vs 0 of 128 |
| 47 | 11–20 | 256 | 254 | 127 | 254 | 127 vs 0 of 128 |

Per lineage, 256 lives on the same 64 fresh geometries with the two factors crossed. These are repeated measurements on three starts. Juvenile only, growing without activation, flipped memory and silent sensors each yielded zero later meals. Waiting for adulthood lost all early meals. The transferred animals ate all early meals before maturity, 500/768 after growth of the first new cell. All 768 straight-ahead post-transfer feeding probes succeeded with odor disabled. Reversing memory alone or exchanging scents alone reversed the initial turn, both together restored it in 768/768. On negative taste cold animals reached the wrong fruit radius 369 times and the correct one zero times. This checks navigation separately from the acceptance gate. The adult at birth was a free mature version of each same winner, not a separately optimized lineage. Six cases favored delayed control in line 11, none favored birth.

[Attachment diagnostic](../../volumes/check_development.cjs) retained the juvenile store after growing the same sensors. Every tick of every trace matched on pose, contacts, signals recorded at the steering input, turns, taste and feeding after excluding stage and raw storage code. Attachment was a post-selection control unavailable to selection. Thus selection found a development pathway acquiring a new capability with continuity. It has not shown that replacing a healthy organ is preferable to extending it. The next experiment should make both routes heritable and vary upkeep or damage independently.

Reproduction from the repository root with Node 22.17.1 and Python 3.13. Choose new output names. The lab builder uses the saved freeze.
~~~powershell
python -S -m volumes.development_memory
node volumes/development.cjs fit new-freeze.json
node volumes/development.cjs test new-freeze.json new-test.json
node volumes/check_development.cjs
python -S -m volumes.build_development
python volumes/check_development_lab.py
~~~
Reran selection and testing in a temporary directory, both files byte-identical to the originals. [Exporter](../../volumes/build_development.py) shares the host with the lab. [Playwright checks](../../volumes/check_development_lab.py) in Chrome passed at 1280 and 390 pixels, including warm, cold, attachment, flip food, supply, lineage, play, pause and restart. Desktop replay reproduced the three held-out meal counts. Local files only.

Advisers agreed on the conditional claim. The blind adviser supplied the founder and adult-from-birth checks and the project adviser asked to separate navigation from biting. Treasurer supported the attachment diagnostic and recommended consolidation. About eight minutes elapsed including manager coordination, two advisers, CPU simulations and checks. No aggregate token meter, no evidence batches or credit. Outstanding cached 2,614,784, uncached 38,057, output 12,612 tokens, none cleared.

Publication note. Lead for independent review. Reused the attachment control (L36) and pinned the frozen motor file to LF after a Windows replay exposed the L38 line-ending problem.
