# Working on Creepy Crawlers

## Leave room to play

This is a hobby lab. Help the owner enjoy discovering how things work. Be exact about what happened and generous about which questions are worth asking. A strange gait, a beautiful pattern or a guess that fell apart can be enough for an evening.

Follow the intent of the request. The owner needn't choose a mode.

- **Explore.** For “what if?” or “show me”, try the idea. Watch a toy, inspect a trace or change one thing. Show the most interesting moment and how to see it again. Say what supplied it and leave explanations tentative. It's fine to finish there.
- **Investigate.** For “why?”, choose the smallest comparison that separates two plausible explanations. Write down what you expect and what would change your mind. A result that rules out your favourite explanation counts.
- **Qualify.** For a school, a reusable part or a replacement claim, use the full evidence and handoff rules below. Bring a discovery here when the owner asks or an active assignment needs it. Keep exploratory cases separate from fresh tests.

Compare first with the creature's own earlier behavior or with the prediction. Bring in industry benchmarks when the owner asks or a specific engineering decision depends on them. When borrowing from other research, lead with an idea we could play with. Keep personal context out of project reports.

Use the [text shelf](agent_shelf/README.md) to compose a response when it helps. Carry the owner's question, the stopping point and anything they want to try themselves through every handoff. Save an odd run before tuning it away. On a new turn, let the owner's words change the goal. A dormant idea can live in one notebook entry until someone wants it again.

To start a new supervisor chat, use the [research supervisor template](SUPERVISOR.md).
To review a worker's result and decide whether to steer or defer a scaffold, use the [reviewer role](REVIEWER.md) and the [replacement backlog](BACKLOG.md).

For new coordinated assignments and deferred replacements, check the [shared local queue](LAB.md) with `python lab.py list`. Claim the item once in the assigned worktree before starting. Keep exploratory sketches in the notebook.

Use the [agent roles](SCHOOLS.md#agent-roles) to decide what you owe the next builder. A builder composes verified shelf parts and names any missing capability at its port. A school worker owns that gap and hands back a reproducible school, frozen checkpoint and evidence. A supervisor defines the acceptance test and verifies which code actually supplies the capability in the live creature.

Use handwritten rules as [scaffolding](SCHOOLS.md#build-with-scaffolding). Give a missing capability a working stand-in so the board can be tested. Name what the scaffold supplies, which port its replacement inherits, and what evidence would retire it. For a learning assignment, the runtime behavior of the target port must come from the frozen learned part and its declared readout. A reference can teach or assess it. Reuse an existing verified part or a demonstrated geometric operation where either already supplies the capability, and record how it does the work.

When two parts should perform mirrored operations, start with one local rule and check whether an oriented join can supply the reversal. Name the signal that changes sign and the quantities that must stay invariant. Test straight wiring, one seam, two seams, and a swap of the physical sides. See [Testing a mirror seam](SCHOOLS.md#testing-a-mirror-seam).

When deciding what to pursue, read [How to choose a research question](SCHOOLS.md#how-to-choose-a-research-question). It follows a surprising observation through competing explanations to an experiment whose result determines the next move.

When a new problem resembles a shelf part, [test the abstraction](SCHOOLS.md#how-to-abstract-a-problem-with-a-homomorphism). Name the operations the map preserves and look for two states it merges that respond differently to the same event.

Start with the decisions in [ROADMAP.md](ROADMAP.md) and the working agreements in [CLAUDE.md](CLAUDE.md). Use [SCHOOLS.md](SCHOOLS.md) when designing an experiment.

For creature behavior, ask what the animal senses, what it needs, and what it should come to want. A mini school trains that reaction. The body chooses how to act on it. For example, a hungry animal sensing a fish may want to seize it. Which arm reaches depends on where the fish is and what the body can do.

Choose the next experiment by finding the first uncertain link between sensation, reaction and action. Check [PARTS.md](PARTS.md) for a sense or movement you can reuse and ask what the geometry already supplies. In the prediction log, name the principle behind your choice and an observation that would change your mind. Use the result to pick the next link to investigate. The [comparison guide](SCHOOLS.md#choosing-the-next-test) gives examples for an uncertain cue, movement, or memory. State whether your evidence comes from an isolated part, a replay on fixed inputs, or a live body where movement changes the next sensation.
