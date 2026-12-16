# Brain design · 16 December 2026

**Keep Aster as the integrated T1 reference. Let a candidate learn beside it before connecting that candidate to steering.** The first design question is whether a better estimate of movement helps the animal get moving again without shrinking the area it explores.

This is a proposal for the next comparison. No genome, active memory or motor setting has changed. See the [research guide](STATE_OF_THE_ART.md) for other bodies and the [evidence log](log/2026-12-16/2348-brain-design.md) for the starting revisions.

## Follow one stalled roll

1. **Sense.** Keep Aster's receptor placement. At each 100 ms sample, pair the delivered roll with the next sensed velocity. Preserve the previous velocity and the orientation of each bond. A requested roll alone cannot tell the animal whether it moved.
2. **Predict before writing.** Keep the nominal lag estimate and score the experienced correction before updating the two faces of the seam. In the proposed comparison an [Atlas reader](volumes/aster_atlas.mjs) also predicts the local residual. Record the selected address, prediction and moving mean. Initially give this reader zero influence on the springs.
3. **Act.** Keep [Aster's signed feedback](volumes/aster.mjs). When the body barely moves, the discrepancy between requested and felt motion loads the springs through the 350 ms and 3 s traces. The field produces motor intent. Trace the load, bend, rounded command and next displacement together. A change in one can disappear at the next step.
4. **Remember.** Test an exact midpoint restart separately from a reconnect that discards transient packets. Before adding [longer retention](frankenbolt-material/README.md), require a later choice to recover the stored distinction after quiet and after a contrary push. Count both retained signs and distinguishable actions.

Pandora coordinates the experiment and Mendel validates the genome. All sensing, learning, motivation and choice stay in the live volume. Transport, safety and scoring remain outside. Check first action, learning and restart with the hive disconnected. Voice and impact sensing remain separate experiments until a controlled change helps the receiver perform its task.

## What earns a connection?

| Evidence | Decision |
|---|---|
| [Aster](frankenbolt-aster/README.md), 12 closed-loop twins. Mean longest powered stall fell from 1.075 s with Storm to 0.625 s. Without learned correction it was 0.700 s and coverage rose from 6.75 to 7.25 squares. Correction worsened forecasts on four recorded runs. | Keep Storm, muted feedback and uncorrected Aster. Use the latter as the coverage comparison. Physical escape remains open. |
| [Recursive Atlas](frankenbolt-aster-atlas/README.md), eight different twins. Mean longest stall was 0.738 s versus 1.238 s with first-level routes. World 1902 supplied 2.7 of 4.0 seconds saved. Live forecast error rose. | Keep the reader experimental. Compare with shuffled addresses at the same depth and frequency of silence. Never rank these eight worlds against Aster's twelve. |
| [Partner Atlas](https://github.com/trbremm/creepy-crawlers/blob/d2264834/frankenbolt-partner-atlas/results.json), three paired simulations on a separate branch. Yin's local prediction error was 0.115 versus 0.147 for first-level routes. Coverage was 5.33 squares versus 10 with the pull muted. Both partners changed together. | Change one partner at a time. Keep learning enabled when muting the pull. The motion score alone cannot justify steering. |
| [Yin box replay](https://github.com/trbremm/creepy-crawlers/blob/f8ba4728/log/2026-12-16/2339-yin-box-events.md), one recorded interval. Muting light changes altered 51 of 60 headings and muting impacts altered 10. | Trace sensory influence through quantization. The replay cannot identify who tapped or where Yin would have gone. |

## Next comparison

Fork the same fresh start into unchanged Aster, a silent learning reader, an active reader and a shuffled reader. Replace only the correction input in the active arms. Hold motor limits, exposure time and starting conditions fixed. Require exact command and inherited state parity for the silent arm. Score forecasts on matched packets separately from movement in closed loop.

Before examining fresh worlds, freeze the protocol and seeds. Compare paired longest powered stalls, total stalled time and 4 cm squares visited. Report every world and repeat the summary leaving each world out. Advance only if the active arm shortens mean longest stalls against both unchanged and shuffled controls without reducing mean coverage or increasing total stalls, and the gain survives each omission. If shuffling matches it, investigate strength and timing of feedback before adding more routes. Independent verification and physical transfer remain separate gates.

## Continuing review

For each material change, record the source revision, mechanism, strongest cut, evidence type, paired outcome and reversal condition. Keep a negative result beside the gain it limits. Update the relevant decision above and link its dated log. Keep unmerged leads distinct from verified parts. Revisit the reference when a challenger wins on the same body and task.
