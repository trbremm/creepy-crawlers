## 2026-12-12 13:08 — Text shelf first wiring and moire replay

[Workflow prediction](1304-prediction-for-the-research-body-workflow.md) · [Wiring prediction](1305-prediction-for-composing-text-shelf-parts.md) · [Shelf](../../agent_shelf/README.md)

Added six handwritten text parts, three boards, a prompt compiler and wiring tests. Connected AGENTS, CLAUDE, SCHOOLS, SUPERVISOR and REVIEWER. The earlier autonomy and toy rules could override an exploration ending. Scoped them to the brief and let a negative result close without another assignment.

Ran python -B -m unittest agent_shelf.test_compose (2 tests passed including seven invalid boards) and python -B agent_shelf/compose.py agent_shelf/together.board. The three prompts share aim f6b90c782fe7 and notice 367290f9f7b1. Manual walkthrough by the author on fixed records follows. No independent agent trials.

- Show me. In the [December 1 plot](../../ca/results/fig_sweep.png) follow the orange line through offsets 2, 3 and 4 in the first panel. From ca/results/sweep_rep{0,1,2}.json, read sweep → still+osc@k → raw → mixed. Percent wrong in the three rows was 23.118 / 31.852 / 16.471, 14.421 / 20.958 / 17.757 and 21.622 / 29.107 / 17.203. Leave the knob there.
- Does it repeat? The middle value rose above both neighbours in 3/3 raw runs and 1/3 after readout healing. This qualifies the [old note](../2026-12-01.md) attributing that spike to one replicate. Recomputed mean pairwise correlations of quadratic residuals over offsets 0–16 using the [plot method](../../ca/plot_sweep.py), 0.074 raw and 0.081 healed. Weak overall agreement still holds. The spot was picked after looking. No evidence here establishes periodic interference.
- Change the request to “let me try the other side”. Keep the replay, drop the proposed action. “Try it for me” instead routes to the builder. An observation alone merges these requests.
- [December 5 pitch](../2026-12-05.md), 11:30. No demonstrated gain over evenly spaced broad sensors. Honour the conditional cancellation and leave rhythm5 dormant. No consolation result or new task required.
- [Rhythm fly](1147-blind-rhythm-fly-shelf-gap-comparison.md). For a learned replacement the six handwritten classifiers do not qualify. Keep the port and existing school requirements.

Both loss of intent and conflicting standing rules were plausible. This walkthrough caught the latter directly. Whether a separate reader preserves intent is open. If a handoff loses it, compare the same moment with and without the goal wire on fresh paired requests.
