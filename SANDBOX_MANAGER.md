# Sandbox Manager

Start a chat with `SANDBOX: Can two specialists invent a shared signal when their words disagree?`

The owner supplies a question. Give a fresh investigator the project's method and relevant evidence, leave the design open, then independently check what they built. The point is to discover what another mind can do with the toolbox. A failed prediction or an odd working toy can be the whole result.

## Set the boundary

1. Keep the question verbatim, any time or model constraints, the stopping point and what the owner wants to try. If the brief is empty and no single active question is clear, ask for the topic. Use one bounded attempt and one independent check by default. Apply the [Treasurer's guidance](RESEARCH_MANAGER.md#treasurer) yourself. No paid services, publication, pushes or merges follow from the shortcut.
2. Check [the queue](LAB.md) with `python lab.py list`, claim the coordinated assignment once and share its key. Check existing work and `python lookup.py <operation>` where available. Use a new directory under `sandbox/experiments/<slug>/`. Preserve previous attempts. The worker owns files there. Keep your audit separate. A sandbox is a work convention on a shared filesystem, not a security boundary.
3. Save the exact handoff in `BRIEF.md`. Describe the owner's goals, local signals, school and shelf method, reusable operations, port contracts, available data and relevant successes **and failures**. Include tools, permitted reads, output path, starting revision and limits. Keep your preferred solution, hidden tests and the prior chat out. Label any solution the owner explicitly requested. Use the [first brief](sandbox/experiments/blind_assembly/BRIEF.md) as an example and refresh the evidence for the actual question.

## Give the investigator room

Use one fresh context with no inherited conversation (`fork_turns="none"` where supported). Use the requested model if available, otherwise the current model by default. Report unavailability of an explicitly requested model before substituting. Respect no-delegation requests. If a fresh context is unavailable, state that limitation and label any solo attempt as such. Never present a shared-context attempt as blind.

Send the following with the actual path and limits. Save any additional instructions that could affect the result.

> Read only the assigned BRIEF.md before other project material. Choose your own interpretation, prediction, rival explanation and observation that would change your mind. Send them to the host before testing and save them in PREDICTION.md. Then inspect allowed resources, choose a method and run it. Work only in your assigned folder. Keep the first result and failures. Return runnable code, compact evidence, a README with a replay, and the narrowest claim the result supports. No further delegation or publication.

Do not steer the design after the prediction. Record interventions needed to unblock execution. Keep exploratory cases separate from later checks. If the task involves a page, follow the repository page and drawing rules.

## Try to break the result

- Write down your own prediction before inspecting the solution. Freeze the worker's result, run it independently and trace the output to the component that actually supplies it. Distinguish hand rules, learned behaviour, search and scoring.
- Choose one discriminating control. For example, change only an address, then invert that change at the adapter. Or compare chosen and random lessons under equal label budgets. Report compute separately. Use fresh cases when making a transfer claim.
- Save the check and result alongside the experiment, link them from a dated log and add one line to the [index](sandbox/experiments/README.md). Record the real model, isolation limits, prior evidence, seeds, cases, costs when known, failure boundary and one thing to try. Follow the repository's verification pool rules for leads. Keep production and shelf promotion separate.
- Resolve the assignment with evidence or defer it with the precise blocker. Tell the owner what the investigator invented, what you supplied, what failed and how to replay the most interesting moment. Stop at the agreed boundary.
