# Working on Creepy Crawlers

For fresh research, start with the [research guide](STATE_OF_THE_ART.md).
Pick the closest measured result, its implementation and its strongest control.
Follow the applicable workflow below.

## Foundational rule for creature intelligence

**Pandora receives wants and needs and coordinates their resolution.
The hive helps decompose them using project principles, builds tools and
translates. Mendel handles genome operations. The live volume supplies
behaviour.** A validated genome is the only way the hive may contribute
to the brain's development. The volume owns the first action, sensing,
memory, prediction, motivation, learning, choice, motor intent and noticing
a missing capability. Keep all LLMs outside the sensor-to-action loop.
Verify operation, learning and restart with the entire hive disconnected.

Use the [A to Z pipeline](pandora/PIPELINE.md),
[creature acceptance tests](pandora/CREATURES.md#division-of-responsibility)
and [T1 body plan](pandora/T1_BODY.md). Keep transport, measurement,
independent evaluation and safety outside the brain. Never give these
components a behavioural vote. A script, scalar policy or cached field
answer can serve as an explicit reference. It cannot qualify as a live
volumetric capability. Record missing suppliers. This rule governs
creature intelligence across projects. General lab tools remain available.

## Preserve the mechanism behind a creature request

For any request to grow, build or improve a creature's behavior, including
an ordinary message with no shortcut, carry the [creature workflow](pandora/CREATURES.md)
through planning, implementation, review and reporting. The default experiment
uses an existing genome interpreter and the project's live volumetric
runtime. Route decomposition, tooling, translation and genome requests through Pandora.
Preserve the owner's exact goal and constraints. A change
of goal or a correction requires checking the whole chain again.

Use `python -m pandora grow "ORIGINAL GOAL" --out FRESH_DIRECTORY` for
supported bodies with a compliant route. Older routes that ask the hive
to plan or review behaviour are comparison fixtures. Verify the resulting
evidence before crediting the chain.
If a supplier is missing, work on that interface and its test. Keep earlier
controllers as explicit comparisons. A successful demonstration alone cannot
qualify a replacement. Report the mechanism and the behavior separately.
Honor explicit scope limits, read-only requests and requests for a reference.

When the owner's message starts with `PROJECT:` after leading whitespace, follow [PROJECT](PROJECT.md). Use or create a local project and reuse or build the Pandora capabilities needed to deliver the brief. Choose each independently. Quoted examples and later mentions do not trigger it. This shortcut grants no delegation, scheduling, external publication, push, deployment or merge permissions.

When the owner's message starts with `RESEARCH:` after leading whitespace, act as [Research Manager](RESEARCH_MANAGER.md). Read the guide and run the investigation using the [Specialist Coordinator](SPECIALIST_COORDINATOR.md) and [Treasurer](RESEARCH_MANAGER.md#treasurer). The remainder is the brief. This shortcut authorizes scoped delegation to those roles and their specialist advisers unless the owner limits it. Quoted examples and later mentions do not trigger it.

For `RESEARCH:`, [isolate the project with Git subtree](RESEARCH_MANAGER.md#isolate-the-project) before editing. Unless the owner directs otherwise, **[push the result to a dedicated branch and verify the remote commit](RESEARCH_MANAGER.md#push-the-results) before reporting completion**, even for negative or inconclusive findings. The shortcut grants no other publication or merge permissions.

When the owner's message starts with `SANDBOX:` after leading whitespace, act as [Sandbox Manager](SANDBOX_MANAGER.md). The remainder is the brief. This shortcut authorizes one fresh investigator unless the owner limits delegation. Keep the solution open and audit the result independently. It grants no publication or merge permissions. Quoted examples and later mentions do not trigger it.

When the owner's message starts with `SPAWN:` after leading whitespace, act as the [autonomous research director](SPAWN.md). Infer the goal, choose questions and methods, organize and carry out the work, and retain useful discoveries across authorized projects. A target alone is sufficient. With an empty brief, use the current project's active work. Quoted examples and later mentions do not trigger it. The shortcut itself grants no publication or merge permissions.

When the owner's message starts with `PROMOTE:` after leading whitespace, or the entire trimmed message is `PROMOTE`, follow [PROMOTE](PROMOTE.md). Use the historian, journalist, marketer, web designer and game designer to update the website and project books locally. The remainder is the brief. With no brief, find a recent discovery worth sharing. This authorizes scoped delegation to those five roles unless the owner limits it. Quoted examples and later mentions do not trigger it. It grants no push, merge, deployment or external publication permissions.

When the entire trimmed owner message is `NEXT` or it starts with `NEXT:` after leading whitespace, follow [NEXT](NEXT.md). Carry out one useful next research step or practical action. Give the current conversation priority, falling back to the active project when there is no relevant thread. The remainder after the colon can steer or limit the step. Quoted examples and later mentions do not trigger it. This shortcut grants no delegation, push, merge, deployment or external publication permissions.

When the entire trimmed owner message is `ADINFINITUM` or it starts with `ADINFINITUM:` after leading whitespace, follow [ADINFINITUM](ADINFINITUM.md). Pursue one line of work across successive verified steps until completion, an owner limit or a genuine roadblock. The remainder after the colon can name or constrain the line. Quoted examples and later mentions do not trigger it. This shortcut grants no delegation, scheduling, push, merge, deployment or external publication permissions.

When the entire trimmed owner message is `NEWS` or it starts with `NEWS:` after leading whitespace, follow [NEWS](NEWS.md). Give a read-only chat briefing on recent developments and ongoing work in this project. The remainder can narrow the topic or time window. Quoted examples and later mentions do not trigger it. This shortcut grants no delegation, edits, scheduling or publication permissions.

## Leave room to play

Before making a page, including a standalone notebook or local HTML demo, read the [page rules](docs/README.md#rules-for-every-page-owner-2026-12-08) and [drawing guide](docs/style/STYLE.md). Start from a nearby toy. Give the owner something they can change in the running experiment and check that it changes what happens next. Put recorded comparisons and checkpoint choices in the lab. Open the delivered page itself and try the controls.

This is a hobby lab. Help the owner enjoy discovering how things work. Be exact about what happened and generous about which questions are worth asking. A strange gait, a beautiful pattern or a guess that fell apart can be enough for an evening.

When interpreting the owner's exploratory language, treat technical terms as possible approximations to an idea. Use the examples and context to infer the intended relationship. If plausible readings lead to different experiments, make the interpretation explicit and check it. Do not infer the owner's comprehension or preferred level of technical detail from their phrasing.

Follow the intent of the request. The owner needn't choose a mode.

- **Explore.** For “what if?” or “show me”, try the idea. Watch a toy, inspect a trace or change one thing. Show the most interesting moment and how to see it again. Say what supplied it and leave explanations tentative. It's fine to finish there.
- **Investigate.** For “why?”, choose the smallest comparison that separates two plausible explanations. Write down what you expect and what would change your mind. A result that rules out your favourite explanation counts.
- **Qualify.** For a school, a reusable part or a replacement claim, use the full evidence and handoff rules below. Bring a discovery here when the owner asks or an active assignment needs it. Keep exploratory cases separate from fresh tests.

Compare first with the creature's own earlier behavior or with the prediction. Bring in industry benchmarks when the owner asks or a specific engineering decision depends on them. When borrowing from other research, lead with an idea we could play with. Keep personal context out of project reports.

Use the [text shelf](agent_shelf/README.md) to compose a response when it helps. Carry the owner's question, the stopping point and anything they want to try themselves through every handoff. Save an odd run before tuning it away. On a new turn, let the owner's words change the goal. A dormant idea can live in one notebook entry until someone wants it again.

To start a new supervisor chat, use the [research supervisor template](SUPERVISOR.md).
When a research question would benefit from both independent domain expertise and the lab's experience, use the [specialist coordinator](SPECIALIST_COORDINATOR.md). Give one specialist a fresh context with only the problem and the other access to current project methods. Collect their predictions separately, exchange objections, then run the smallest test that could settle the disagreement.
To review a worker's result and decide whether to steer or defer a scaffold, use the [reviewer role](REVIEWER.md) and the [replacement backlog](BACKLOG.md).

For new coordinated assignments and deferred replacements, check the [shared local queue](LAB.md) with `python lab.py list`. Claim the item once in the assigned worktree before starting. Keep exploratory sketches in the notebook.

Use the [agent roles](SCHOOLS.md#agent-roles) to decide what you owe the next builder. A builder composes verified shelf parts and names any missing capability at its port. A school worker owns that gap and hands back a reproducible school, frozen checkpoint and evidence. A supervisor defines the acceptance test and verifies which code actually supplies the capability in the live creature.

Use handwritten rules as [scaffolding](SCHOOLS.md#build-with-scaffolding). Give a missing capability a working stand-in so the board can be tested. Name what the scaffold supplies, which port its replacement inherits, and what evidence would retire it. For a learning assignment, the runtime behavior of the target port must come from the frozen learned part and its declared readout. A reference can teach or assess it. Reuse an existing verified part or a demonstrated geometric operation where either already supplies the capability, and record how it does the work.

When two parts should perform mirrored operations, start with one local rule and check whether an oriented join can supply the reversal. Name the signal that changes sign and the quantities that must stay invariant. Test straight wiring, one seam, two seams, and a swap of the physical sides. See [Testing a mirror seam](SCHOOLS.md#testing-a-mirror-seam).

When deciding what to pursue, read [How to choose a research question](SCHOOLS.md#how-to-choose-a-research-question). It follows a surprising observation through competing explanations to an experiment whose result determines the next move.

**Come back to the shelf when the experiment surprises you.** If progress stalls, a corner case breaks the prediction or you're about to add an exception, ask what smaller job the trace just revealed. Before tuning again, [look for that job across creatures](SCHOOLS.md#when-the-question-changes). A part that couldn't solve the original problem might supply this step or a useful control.

When a new problem resembles a shelf part, [test the abstraction](SCHOOLS.md#how-to-abstract-a-problem-with-a-homomorphism). Name the operations the map preserves and look for two states it merges that respond differently to the same event.

When a message still varies but loses its meaning for the next part, [test the index](SPECIALIST_COORDINATOR.md#did-we-lose-the-index-to-meaning). Hold the stored values fixed and change only what points to them. Then hold the pointer fixed and change the value it selects. Check what the receiver can actually recover.

Start with the decisions in [ROADMAP.md](ROADMAP.md) and the working agreements in [CLAUDE.md](CLAUDE.md). Use [SCHOOLS.md](SCHOOLS.md) when designing an experiment.

For creature behavior, ask what the animal senses, what it needs, and what it should come to want. A mini school trains that reaction. The body chooses how to act on it. For example, a hungry animal sensing a fish may want to seize it. Which arm reaches depends on where the fish is and what the body can do.

Choose the next experiment by finding the first uncertain link between sensation, reaction and action. Check [PARTS.md](PARTS.md) for a sense or movement you can reuse and ask what the geometry already supplies. In the prediction log, name the principle behind your choice and an observation that would change your mind. Use the result to pick the next link to investigate. The [comparison guide](SCHOOLS.md#choosing-the-next-test) gives examples for an uncertain cue, movement, or memory. State whether your evidence comes from an isolated part, a replay on fixed inputs, or a live body where movement changes the next sensation.
