## 2026-12-13 12:08 — Workflow as a volume: design and predictions (Claude's rival line)

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L24 Volumes must average, not sum: a summing part works only at its trained density and point places. **Do:** density-averaged links (`DenseStrip(norm=True)`) and a mixed-density school for every new 
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Owner 12-13 11:07 UTC: "RESEARCH: run a competing research on applying the principles of this project to the workflow itself (codex is also doing that)". Rival line; written **before** reading Codex's workflow/hive work (agent_shelf/DESIGN.md, BACKLOG breakdown, lab.py, hive PRs 265-281, 295). Research Manager, Treasurer and Specialist Coordinator are played by one agent (claude:ave3hl) in sequence; no subagents.

Lookup: L24 (average, not sum) is the one lesson that fired, and it is the core of my reading below. L01 (a part that wins alone can lose in the creature) and L09 (exact-rule controls first) are reused as method.

### My reading of "the project's principles", applied to the workflow

Treat the workflow as a volume whose points are agents (sessions) and whose links are the shared files they read and write. Then the project's findings make specific, checkable claims:

1. **Average, not sum (L24, finding 11).** A part that sums over its neighbours works only at its trained density. In the workflow, every rule, lesson, debt item and pool lead is added to what *every* agent must read (CLAUDE.md + AGENTS.md + start-of-session `debt/show.py`). That is a summing input: it grows with the number of agents and rules. A density-robust workflow gives each agent a bounded, local input (only what its files touch), the way LESSONS.md's 80-line cap and `--diff` reflexes already do for lessons.
2. **Handwritten rules as scaffolds, replaced by checked parts.** A prose rule in AGENTS.md is a hand rule; a CI check is a frozen part with a test at its port. The project's claim is that scaffolds are fine only until a checked part replaces them. Prediction: prose rules decay as the workflow grows; checked rules hold.
3. **Verification by someone other than the author.** The pool is the workflow's "control". It only works if verdicts keep up with submissions as density rises.
4. **Toddler first / surprise.** Not tested here (no cheap measure); kept as proposals.

### Cheapest tests on the real workflow (repo history, no new runs)

- **T1 density (summing input).** Words an agent must read at session start (CLAUDE.md + AGENTS.md + `debt/show.py` output) per day, against agents active per day (distinct session labels).
- **T2 prose vs checked rules.** Compliance on merged PRs/log entries for prose-only rules vs CI-checked rules.
  - Prose: PR body fills "Lookup and reuse" (rule PR 282, 12-13); log entries that report a result name a lesson or shelf part; merged result PRs touch `docs/journal/`; ≥3 seeds stated.
  - Checked (control, should be ~100% by construction): log file names, density blocks.
- **T3 pool throughput.** Leads submitted vs independent verdicts (verified/failed/reframed), median wait, by day.

### Predictions (written before measuring)

- P1: mandatory start-of-session reading grew at least 2x from 12-08 to 12-13 while no rule text was retired (summing). Confidence moderate.
- P2: prose rules are followed in under half of the cases they cover after their first day; checked rules ~100%. The "Lookup and reuse" PR section is filled in under 50% of PRs merged after PR 282. Confidence moderate.
- P3: under a third of pool leads have an independent verdict; the backlog grows with the day's agent count. Confidence high (show.py lists mostly `submit`).
- What would change my mind: prose compliance ≥80% (then the workflow does not need checked parts, prose scales), or verdicts keeping pace with submissions.

### Proposals the tests are meant to decide (not yet applied; rule changes go to the owner)

- A. **Bounded input per agent ("averaging")**: a fixed reading budget at session start, filled by what the agent's branch/files touch (reflex routing), not by everything open.
- B. **Promote prose rules to checked reflexes or retire them**, one at a time, the way hand rules are replaced by schooled parts; cap the always-read instructions like LESSONS.md's 80.
- C. **Verification as a schooled habit**: route each pool lead to the next agent whose files it touches, and make the rerun command machine-runnable so a verdict is a replay, not a re-study.
