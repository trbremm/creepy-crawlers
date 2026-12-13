## 2026-12-13 14:34 — Are opposite zero phases stable under repeated cues

<!-- Lookup for this title (python lookup.py <words> for more):
  reflex L103 (you changed agent_shelf/emergence/bridges.json) Two odd histories passed 4,096 continuations each while their averaged state failed all of them in two clouds. **Do:** test the replacement state itself through multiple future ste
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->

L103. After 128 zeros the selected states alternate, and measured infinity
norms for the six-step Jacobian at the centres are .093 and .316 in 442,
.246 and .417 in 446. Validate a neighbourhood rather than just the
point. Predict a six-zero return contracts on boxes of radius 1e-6
around each phase and the original states enter them within 120 zeros.
This tests stable phase under the repeated-zero rule, not separation
under the parity criterion. No extension of the network search.

Zero returns contract on both boxes for both networks. The strongest computed upper norm was below .417. The centres exchange under one tick to numerical precision and the contraction bound checks the exchange of fixed points. This explains a possible phase mechanism without proving the original correct set disconnected. [Replay](../../agent_shelf/PATHS.md).
