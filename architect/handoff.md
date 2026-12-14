# Founding assignment · 2026-12-14

The original owner message in the Project Architect founding conversation is authoritative. These are verbatim clauses for the first cycle. No access to that conversation is needed to run the tools.

| Card | Owner wording | Delivery and stopping point |
|---|---|---|
| NEED | “If the project has no authorized feature assignment yet, complete the repository observation, knowledge map and a non-invasive developmental experiment using existing examples.” | [Map and startup](README.md), [nine contracts](registry.json), [experiment](replay.json) |
| USE | “Use existing project infrastructure wherever appropriate.” | Git, Python AST, unittest, Node, lab notebook and existing test inputs |
| KEEP | “Keep Architect's experimental infrastructure isolated from production behavior.” | Local Python package, no runtime dependency, no CI changes or services |
| STOP | “Do not invent business requirements or make speculative production changes to demonstrate the architecture.” | Preview only. No feature, shared action, publication or merge. |
| INHERIT | “Acquire one useful capability. Preserve it. Then use that capability to make the next development task easier.” | [Genome](genome.json), [experience](experience.json), [tests](test_core.py) and second check on engine |

The first job is to construct a reviewable verification plan for a changed volume module. A generator for new creature behavior would require an authorized feature and new acceptance decisions. Neither was supplied.

## What survived the first comparison

Base 518229e299b37e53fb0d5237b94d5d95d15d1ff1 plus local work. The core volume compiler arrived in f9843b24. The checkout already had newer local changes to it. Relations and its suites were untracked, so an earlier Git snapshot could not replay this example. Discovery used diagrams and morph. The relations filenames were visible. Their contents and guide were withheld from design until the first compiler ran. See [prediction and first failure](../log/2026-12-14/1008-project-architect-predicts-volume-test-consumers.md).

The reference is the four procedures named in volumes/RELATIONS.md, counting the two unittest modules separately. Matching a procedure does not establish behavioral coverage.

| Method on the held-out input | Documented suites found | Other documented checks found | Cost or missing distinction |
|---|---:|---:|---|
| Manual same-stem prediction | 1/2 | 0/2 | Missed robot |
| Founding registry plus naming | 1/2 | 0/2 | No relations entry before evaluation |
| Frozen reverse imports | 2/2 | 0/2 | 7 extra suites, silent about scripts and missing direct contract |
| After reading the guide | 2/2 | 2/2 | 9 suites and 13 script candidates, including 11 indirect scripts. This row is fitted to the example. |

These are retrieval comparisons in one session. No independent coding speed, engineering cost savings or generalization estimate. A warm scan reused 980 Python parses and reparsed zero unchanged files. It still reads Python bytes and resolves the graph. Editing and maintaining the registry, probe and tests costs time. No fresh-session evaluation yet.

**Runtime check.** The nine suites ran 48 tests. 47 passed and Native batch skipped without cl. Only test_relations invoked relations functions in the observed thread. Of 32 equal pairs, forcing the middle low separated 12, while leaving it alone separated zero. The test also edits the relation tree inside a robot and checks actuator outputs. See [test_cuts and test_inheritance](../volumes/test_relations.py). The offline worker and CLI subprocesses ran outside the profile. No physical deployment, radial checkpoint replay, browser run or native validation is claimed. The additional memory class test and all 12 engine checks passed. Five Architect tests cover invalid plans, cycles, aliases, staleness, incremental changes and an actual plan. The initial incremental test supplied literal backslashes instead of Git NUL delimiters. Correcting the fixture made the add, edit and delete comparison meaningful.

**Reuse.** The second query on engine missed the project script's bare import. Launching the check confirmed the consumer. The revised tool reports volumes/check_engine.py line 9 separately as a possible sibling import. The genome now retains indirect candidates, distinguishes documented intent from execution and exposes checks outside unittest. Recorded fingerprints are partial. Refresh after changes to fixtures, environment or untracked dependencies even if hashes still match.

**Next experiment.** Reserve a new volume family with a documented script and a conditional part. Freeze the planner before opening its tests. Compare static distance alone with ranking by observed calls under two different input descriptors, keeping the suite fixed. Require every documented check to remain discoverable. Record whether the first ranked suite exercises the requested function and the first missing dependency. If child execution explains a miss, instrument only the reviewed child before investing in more graph rules. Human review still selects acceptable side effects, validates domain meaning, designs interventions and decides what to change.
