# How did a timing change at right 4 reach left 3?

Prediction before running. Reuse L231 and the [seed 203 challenge](0421-kraken-pressure-erasure.md) in the spirit of the Historian [swap witness](../2026-12-17/2157-swap-witness.md). Lookup returned no direct relay test. Pandora's storage-pressure route is unrelated.

Reconstruct the early and late return to right 4 at practice lesson 5 on (10,4). Across the remaining 136 lessons track every active write to left 3, the incoming pulse at tick 14, the source echo at 9 and the reward. Identify the first write differing by more than 1e-6 in incoming amplitude and the largest by absolute difference. I predict at least one such write and expect that exchanging only the largest differing return for one tick will swap the later 11-answer response to (3,9) in both directions. Compare every left 3 write individually, an adjacent leaf and matched adjacent time controls, the incoming echo and the final memory. Keep the same teacher and all later lessons. Before the challenge check the entire 256-choice unit grid after each transfer. Only an exchange that preserves those choices and swaps the challenged response counts as hidden transfer. This is a selected history in an isolated simulated graph.

Prediction after seeing the transfers. At lesson 11 the source echo changes sign, while the two reflection amplitudes have the same sign. At lesson 30 opposite choices produce opposite rewards but identical reflected values because the decision gates the pulse. Test exchange of sign alone versus magnitude alone for the echo at 11. Predict sign suffices, magnitude fails. Then freeze the remaining training rewards to each recipient's original sequence after exchanging the descending wave. Predict loss of exact hidden transfer because later choice-dependent feedback helped maintain agreement. Matching the recorded pulse can make it wrong for the new choice.

## Results

[Phone trace](../../kraken/results/wave-v1/relay.png) and [paired records](../../kraken/results/wave-v1/relay.json). Only right 4 differed among the 32 stores immediately after lesson 5. Lesson 11 on (3,4) was both the first and largest differing return among 12 active left 3 writes. Before it left 3 held -0.018190 in both runs. Both chose positive and received negative feedback. Right 4 held +0.029116 in the early history and -0.035910 in the late history. The right echo at tick 9 was +0.036756 versus -0.045274. It gated a return at tick 14 of -0.220687 versus +0.347138. The write set left port 3 at -0.224319 versus +0.306050.

After 130 more lessons the 256 binary decisions agreed. Left 3 now held +0.869676 versus +1.067979. The single challenge (3,9) then took only the early history below zero. Exchanging the descending wave at 11 in either direction preserved all pre-challenge choices and transferred every one of the 11 later differences. No other single incoming swap at an active left 3 write did this. Exchanging only the final left 3 memory also worked.

### Sign, strength and feedback

At lesson 11 the whole echo or just its sign transferred the later choices both ways. Exchanging only its magnitude, the reflected outcome at tick 9, a neighboring return or an adjacent time sample did not. The sign exchange changed a global gate, while the descending intervention changed only the destination sample. Neither establishes that the path is unique.

Across the remaining practice from lesson 6, the two unmodified histories received different feedback only on lessons 30, 31, 54 and 101. At 30 the decision and feedback signs both reversed, giving exactly +1 for both reflections under saturation. After exchanging the wave at 11, replaying the recipient's original reward pulses through lesson 141 caused 16 pre-challenge decisions to differ from baseline in each direction and changed the challenge choice to negative. Both failed the hidden transfer criterion. Replaying a recipient's own outcomes without a swap reproduced its full state. The original effect depends on continuing interaction with the teacher. Frozen pulses can contradict the new choices.

Run from repository root with archived grove genomes.

    python -m cajal.grove_relay
    python cajal/grove_relay_plot.py

The plot uses Pillow and Windows Segoe UI. The erasure panel replayed identically with the new hook, and the added controls reproduced the original relay results. This is a retrospective case in a fixed circuit. The next physical check is whether cutting pressure modulation only after first contact changes release. A separate opportunity is to test whether a local echo swap predicts challenge transfer in fresh worlds without revealing the future to the selector.
