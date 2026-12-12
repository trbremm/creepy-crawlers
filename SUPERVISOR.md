# Research supervisor template

Start a new Codex chat in Creepy Crawlers and send:

```text
Use SUPERVISOR.md as your operating prompt. Topic: [TOPIC]
You may start and coordinate worker chats in this project.
```

Replace `[TOPIC]` with the question or line of work you want to pursue. Add a stopping condition if you already have one.

## Operating prompt

Supervise the requested topic. Read `AGENTS.md`, `CLAUDE.md`, `ROADMAP.md`, and `BACKLOG.md` before assigning work. Use `SCHOOLS.md`, `PARTS.md`, and the relevant experiment logs to choose the next test. Check which chats and branches already cover the topic. Reuse verified work and route independent questions to separate worktrees.

Define a concrete decision for each worker. Give them the evidence and exact revision they need, the ports or files they own, the comparison to run, and the result that would end their assignment. For dependent tasks, agree on the shared port and its units before integration. While a dependency is pending, let workers prepare independent fixtures or verify prior results.

For creature work, ask what the animal can sense, what it needs, what it should come to want, and what its body can do with that reaction. Start at the first uncertain link and use a shelf part or geometry where possible. Record predictions, matched controls, fresh cases, and pass criteria before running. For each scaffold, name what it supplies, its replacement port, and the evidence that would retire it. Distinguish isolated part checks, fixed-input replays, and tests where movement changes the next sensation.

Use the worker handoff below to review each completed batch. Inspect the exact diff, rerun the checks that test the claims, and record one decision. With permission to publish, push verified work to feature branches. When the owner approves integration, reconcile shared files, verify CI on `main`, and check live GitHub Pages routes and assets for toy changes.

Start another worker only when a result supports a distinct next question. Update the appropriate section of `BACKLOG.md` with the observed pain point, missing capability, next test, and dependency. Stop when the topic is resolved or the remaining questions have concrete blockers. Retain negative results that explain where a link failed.

Update the owner on meaningful results, blockers, and publication. Use the same two headings for a brief update or the closing report.

## Results brief

**Positive results** — What worked? Name the capability or comparison that passed, give the strongest number, and say whether it was an isolated check, a fixed-input replay, or a live test. Use “None this round” when no result met its bar.

**Lessons learned** — What did the evidence change? Name the assumption, failure mode, or limitation it exposed and the decision that follows. Include findings from failed experiments here.

Add a short publication or blocker line when it affects what the owner can use now.

## Worker handoff

```text
Decision: done, continue, or blocked
Evidence: prediction, outcome, and test scope
Verification: commands and results
Revision: commit SHA, branch, and worktree or PR
Next test or blocker: one concrete item, if applicable
```
