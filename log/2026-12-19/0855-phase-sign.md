# Does a curved pupil distinguish phase sign? Refs #818

Prediction before replay, codex:phase19. L98 separates relative phase from a signed product and L231 suggests testing sign at the actual receiver. The return stack in the growth brief does not supply a wave detector. Reuse eb02f0e81 lab 341 and the original curved pupil. I expect the original numbers, including a complete failure after a half-turn, to repeat. At constant input energy and geometry a change from positive to negative offset alone should never flip a move, even at quadrature. A single disagreement challenges that invariance. Compare both signs at one third, one half, two thirds and one full pi. Check both forced moves and the competing transports.

## One-step bench

Source eb02f0e81da21fb650e3ece548419576999779ff, replay branch base 4ab0f71b0. The pupil, worker, Voice, board and exam files agree across these revisions. Python 3.13 and Node 22.17.1. From the root run the original `python -m pandora.breadth_phase` and compare the three JSON lines as an array to results/2026-12-18/1939-breadth-phase.json. Run `python -m pandora.phase_sign_818` for the extra matched comparisons. See results/2026-12-19/0855-phase-sign.jsonl for every discrepancy as [index, positive [move, report], negative [move, report]]. The low four bits of the zero-based index select entrance, cue, truth and foil respectively, and the quotient by 16 gives the common phase index. Seeds 11, 29 and 47 each have 128 rows, only 16 task cases with eight rotations.

Each pair pupil trained for 12,000 episodes. Require its original saved state digest. Restore for every exam, leaving geometry, receptor registration, common phase, truth, foil, entrance and payoff unchanged. The environment supplies a gap of zero or pi that identifies the useful move. The exam adds or subtracts an offset on the second carrier. Individual input powers remain one each. The supplied power detector in volumes/curved_inquiry.mjs measures the squared magnitude of the sum divided by four. A half-turn exchanges constructive and destructive interference. Flipping only the sign of the offset at a binary gap preserves detector power in exact arithmetic. Neither training nor testing interprets the sign as a label.

## Failed prediction and diagnostic

| Offset magnitude | Useful + / − | Correct report + / − | Different moves | Different move or report | Useful after rounding, either sign |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0 | 384 / 384 | 384 / 384 | 0 | 0 | 384 |
| π/3 | 360 / 364 | 372 / 374 | 12 | 12 | 352 |
| π/2 | 192 / 188 | 272 / 266 | 4 | 10 | 192 |
| 2π/3 | 40 / 40 | 186 / 188 | 8 | 8 | 32 |
| π | 0 / 0 | 192 / 192 | 0 | 0 | 0 |

Each column has 384 cases per angle and sign. At both half-turns every move flipped compared to the unshifted cue. At the three intermediate magnitudes 24/1,152 paired moves differed and six more differed only in report. At 2π/3 the pooled usefulness tied while eight decisions differed. Seed 11 supplied all 12 move discrepancies at π/3. Seed 29 supplied four at π/2. Seeds 11 and 47 supplied four each at 2π/3.

After seeing these failures I predicted that rounding only interference power to 12 decimal places in an isolated exam worker would remove every sign difference. This is post hoc. The unchanged worker reproduced the first pass exactly. Rounding changed 54 individual move/report rows across both signs and removed every paired discrepancy while preserving both endpoints. It also changed intermediate usefulness. This implicates precision sensitivity in this setup. It does not identify which downstream decision amplifies the difference or establish learned signed phase sensing. Next record the first diverging route or readout at fixed detector values separated by one representable step.

Codex designed the comparisons and wrote the diagnostic. No external model ran inside the replay. Initial sparse attempts lacked agent_shelf, the founder genome, fly and memory exports, and Insight for the draft. Expanded the checkout and retried. No modifications to the original detector. This is independent bench evidence with a draft for handoff, no new body or site.

## Pool handoff

The full reference replay matched all three archived records exactly, including states, births, early controls and report counts. Pair, direct, parallel and shared each selected 384/384 useful moves and had identical stored digests within each seed. Forced stay and forced change each scored 192/384 useful. Reversing payoff at exam gave 0/384 useful, while retraining with reversed payoff gave 384/384. Three training seeds, the supplied detector, fixed legal actions, reward, layout and registrations are accounted for. The worker blocks network calls, verifies saved-state identity and repeats the native exams after process restart. Oppenheimer returned the original 1939 study and L198's equal-score warning applies to 2π/3.

Release for further verification. Fresh offsets test the same task cases. No fresh world or independent task family, density sweep with jitter, averaged links, typed part and port, moving body or compiler replay. The bench claim does not itself require a body or a new compiler part. The full qualification checklist remains open.
