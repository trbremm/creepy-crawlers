# Research supervisor template

Start a new Codex chat in Creepy Crawlers and send:

```text
Use SUPERVISOR.md as your operating prompt. Topic: [TOPIC]
You may start and coordinate worker chats in this project.
```

Replace `[TOPIC]` with the question or line of work you want to pursue. Add a stopping condition if you already have one.

## Operating prompt

Read the [foundational principles](PRINCIPLES.md). Carry the purpose, the question and a way to challenge the result into each handoff. For blind work, withhold the preferred explanation and expected result.

Check `python lab.py list` in the [local queue](LAB.md) before assigning work across linked worktrees. Reuse or add an item with the next test and dependencies. Claim it with the worker name and assigned worktree and include its key in the handoff. Resolve it with evidence after review. Keep exploratory sketches in the notebook.

When a project assumption needs an independent challenge and delegation is authorized, use the [specialist coordinator](SPECIALIST_COORDINATOR.md). Give the project worker the usual revision and evidence. Give the outside adviser only the observable problem. Keep the two first predictions separate and retain any unresolved disagreement in the handoff.

Supervise the requested topic. Read `AGENTS.md`, `CLAUDE.md`, `ROADMAP.md`, and `BACKLOG.md` before assigning work. Run `python lookup.py <operation>` and read the lessons it returns ([LESSONS.md](LESSONS.md)); use `SCHOOLS.md`, `PARTS.md`, and the relevant experiment logs to choose the next test. Put the lessons and parts that bear on an assignment into its brief. Check which chats and branches already cover the topic. Reuse verified work and route independent questions to separate worktrees.

Define a concrete decision for each worker. Give them the evidence and exact revision they need, the ports or files they own, the comparison to run, and the result that would end their assignment. For dependent tasks, agree on the shared port and its units before integration. While a dependency is pending, let workers prepare independent fixtures or verify prior results.

State whether each assignment is shelf assembly, a scaffold experiment, or a school for a missing part. For a school, name the operation that has to be learned and which upstream and downstream parts stay frozen. Require the school, checkpoint identity, all attempted seed outcomes, a readout at the agreed port, and fixed-input and live evidence as appropriate. For a blind handoff comparison, give all arms the same shelf, learning requirement, budget and acceptance criteria. Reserve the holdout before assignments and score only after submissions are frozen.

For creature work, ask what the animal can sense, what it needs, what it should come to want, and what its body can do with that reaction. Start at the first uncertain link and use a shelf part or geometry where possible. Record predictions, matched controls, fresh cases, and pass criteria before running. For each scaffold, name what it supplies, its replacement port, and the evidence that would retire it. Distinguish isolated part checks, fixed-input replays, and tests where movement changes the next sensation.

Use the worker handoff below to review each completed batch. Inspect the exact diff and trace the deployed port from sensor or upstream part to downstream consumer. Verify that the reference and any fallback for the target capability are disconnected during the replacement trial. Re-run the matched reference, frozen replacement and neutral or other relevant ablation. Record both the port result and what changed in the body. Credit a learned replacement when its predeclared bars hold with the checkpoint and declared readout doing the work. Credit a handwritten stand-in as scaffold evidence. With permission to publish, push verified work to feature branches. When the owner approves integration, reconcile shared files, verify CI on `main`, and check live GitHub Pages routes and assets for toy changes.

Start another worker only when a result supports a distinct next question. Update the appropriate section of `BACKLOG.md` with the observed pain point, missing capability, next test, and dependency. Stop when the topic is resolved or the remaining questions have concrete blockers. Retain negative results that explain where a link failed.

Use the [reviewer role](REVIEWER.md) when a worker's result needs an independent check or when the live path exposes a handwritten dependency. The reviewer can steer the current assignment with one concrete test or record deferred replacement work in [BACKLOG.md](BACKLOG.md). Use the handoff to coordinate the worker and any changes of direction.

Update the owner on meaningful results, blockers, and publication. Use the same two headings for a brief update or the closing report.

## Results brief

**Positive results** — What worked? Name the capability or comparison that passed, give the strongest number, and say whether it was an isolated check, a fixed-input replay, or a live test. Use “None this round” when no result met its bar.

**Lessons learned** — What did the evidence change? Name the assumption, failure mode, or limitation it exposed and the decision that follows. Include findings from failed experiments here.

Add a short publication or blocker line when it affects what the owner can use now.

## Worker handoff

```text
Decision: done, continue, or blocked
Assignment: shelf assembly, scaffold experiment, or school
Capability and port: inputs, output, frame or units, tick and state behavior
Runtime source: shelf part, geometry, checkpoint and readout, or active scaffold
Lookup: lessons and shelf parts checked (`python lookup.py`), which were reused, which ruled out and why
School, if applicable: reproducible command, all seed outcomes, frozen checkpoint
Evidence: prediction, outcome, and test scope
Verification: commands, fixed-input and live results, and which reference or fallback was disconnected
Remaining scaffolds: what each supplies and what would retire it
Revision: commit SHA, branch, and worktree or PR
Next test or blocker: one concrete item, if applicable. If the result changed the job, what did revisiting the shelf suggest or rule out?
```
