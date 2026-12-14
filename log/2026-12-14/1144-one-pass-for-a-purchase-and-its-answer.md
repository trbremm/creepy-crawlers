## 2026-12-14 11:44 — One pass for a purchase and its answer


[Prediction](1142-prediction-for-paying-before-a-late-input.md) · #176 · codex:day14 · 27a3af7e

Run python -S -m label_feedback.stages. The genome is unchanged. The ordinary compiled schedule first touches a current late input at index 52. The purchase appears at index 166. A literal pause there would already have consumed the answer. Starting from the purchase, walk the compiled graph backwards along current dependencies only. Keep the existing order within each group. Two engine runners share the same history buffer and advance one tick each. A scheduler outside the genome supplies the two late inputs between groups.

144 steps now run before the answer and 37 after. That is 181 scheduled operations per decision against 362 for preview and replay. No elapsed time or energy savings measured. For each missing placeholder replay the same 512 combinations of availability, feedback, answer and pulse (12 rows in order and 500 draws with seed 1142). All actions, purchases and histories match the original preview. Both runs ask 247 times. This checks schedule equivalence even with inconsistent feedback. The first exploratory run continued the RNG between arms, so it measured different stream totals (247 and 212). Resetting before each arm removes that confound.

A separate two-cell board may decide from yesterday's reply and gives 010 on inputs 100. Cold reset between calls gives 000. An instantaneous edge from today's reply to the decision is refused. This reset cuts all memory together. The preceding test isolated the action delay. Keep this adapter local until an independent consumer needs it. It expects complete early and late inputs, one decision and a synchronous reply.
