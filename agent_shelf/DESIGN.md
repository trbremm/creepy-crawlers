# From a sentence to a testable brain

The owner's long-term question is how a natural-language request could become a volumetric brain. A useful intermediate product is a pair of situations where two plausible brains would act differently. Save those situations before choosing a part. They let a later builder check the choice even if a different reader wrote the wiring.

## Before committing to a reading

[The leaf experiment](LEAVES.md) starts with four completions of one sentence. A designer can test which first computation keeps the most later choices open. Keep the timing explicit. If the partner can be chosen after clarification, more options survive than when the whole code must be installed first. A leaf's usefulness also depends on whether a sensor can change, disappear or become stuck on.

## One decision the compiler can check

> Let memory overrule the eyes.

Two candidate circuits accept the same two signed inputs. One gives the previously committed turn more influence. The other gives the current eye signal more influence. If both point left, either circuit looks plausible. Make the eyes ask for right while memory asks for left. Then reverse both signals. Write down when the output should change and how large it must be to matter.

For this example the eye drives steer, memory drives commit, and positive means right. The board receives the held turn from outside. At tick 0 give it +.4 and -.4. At tick 1 require a left turn within .2 of -.4. Changing the sentence to "Let the eyes overrule memory" reverses the expected sign. Exchanging the external roles reverses it again. Changing the candidate names should have no physical effect.

[Both compiled candidates](../log/2026-12-13/0957-same-shaped-inputs-pass-replay-and-turn-in.md) passed their own generated board replays and their shared frozen part's school replay. Only one met the first request. The original cases also caught the swap when held fixed across candidates. The [compiler](../volumes/artifacts.py) can already check a supplied reference. The design problem is deciding what that reference must demand.

## What the language reader actually supplied

[Direct choice](../log/2026-12-13/1003-paraphrase-agreement-can-preserve-the-wrong.md) from measured conflict traces preserved the same board across all eight paraphrase pairs. Only two pairs were correct both times. Asking which input should win gave seven correct readings out of eight. Even with the input explicitly named, the reader picked the right circuit on only two of four trials for each evidence format.

A [handwritten behavioral test](../log/2026-12-13/1005-behavioral-selection-inherits-one-wrong-reading.md) kept the seven good readings. It also implemented the mistake. When memory was X, the reader correctly understood "Let memory overrule the eyes" but assigned priority to Y for "The eyes should yield to memory." The selected circuit then turned toward the eyes. Replaying a correct implementation of the wrong goal cannot catch that error.

A next experiment could ask the builder to generate the smallest clash that separates its two proposed interpretations. Hold out the answer until a second reader or the owner has judged which action the sentence requires. Score the proposed clash, the interpretation and the executed response separately. Compare against always using the supplied clash. A question worth asking is whether the builder notices a missing condition before confidently wiring the wrong response.

The [fresh arithmetic comparison](../log/2026-12-13/1012-more-agreement-on-margins-includes-seven-shared.md) exposes the same risk. Two expanded definitions raised paraphrase agreement from 15 to 19 of 24 pairs while correct agreement fell from 15 to 12. An evaluator that rewarded agreement alone would prefer the change. Include both a paraphrase that should preserve the action and a near neighbour that must change it.

## Working principles and ways to break them

| Before accepting a design | Smallest useful challenge | Where it came from |
|---|---|---|
| State the requested relationship separately from the facts. | Keep 38 and 14 fixed. Ask for the sum, margin and winning count. A reader must distinguish 52, 24 and 38. Rephrase the margin from the other side. | [Menu comparison](../log/2026-12-13/0929-explicit-hive-definitions-lose-the-winning.md) |
| Check every competing operation when one description changes. | Change only MAX. Rerun a sum that was already right. A change to an apparently unrelated answer exposes coupling in the selector. | [Four broken sums](../log/2026-12-13/0947-changing-only-max-can-break-a-real-sum-in-both.md) |
| Give each input a role, direction and time as well as a type. | Swap two compatible inputs and oppose them. A test that both candidates pass cannot select between them. | [Antenna override](../volumes/boards/strip_libbug_scanover.json) |
| Test extraction, communication, selection and execution separately. | Restore the correct address while leaving the tape fixed. If the read still fails, inspect the consumer before replacing the sender. | [Correct head, constant answer](../log/2026-12-13/0911-earlier-printed-answers-shift-odds-while-the.md) |
| Keep the information needed for the next operation. | A mean can preserve XOR and merge 01 with 10. Set the first operand to zero and ask again. The two results must now differ. | [Edits and joins](../log/2026-12-13/0915-same-edited-score-different-cost-to-recover-the.md) |
| Keep the intended behavior independent of the proposed wiring. | Replay the same external target against both builds. A trace recorded from each new build is useful for checking its execution on another backend. It cannot say which behavior was wanted. | [Replay and timing](../volumes/QUICKSTART.md) |

## What a builder should keep

Keep the original sentence beside the interpretation, source-to-port bindings, checkpoint and density, signed input trace, expected output interval and tick, and the first disagreement. Keep the alternatives that still fit. If their actions diverge in a situation the request leaves unspecified, that situation is a concrete question for the owner. If no candidate meets a clear requirement, [name the missing capability at its port](../SCHOOLS.md) and retain the failing case for a school.

These are proposed design practices from fixed-input experiments. The examples supply meanings and acceptance cases by hand. A future autonomous builder would need to obtain or independently validate those expectations, find parts beyond a supplied pair, and test the resulting loop where action changes the next sensation.
