## 2026-12-13 10:05 — Behavioral selection inherits one wrong reading

[Prediction](1004-prediction-for-choosing-the-circuit-by-opposing.md) · [Selection and traces](../../agent_shelf/routing/select-by-test.json) · [Design principles](../../agent_shelf/DESIGN.md)

Lab #28. Run python -B select_by_test.py from agent_shelf/routing. Reuse eight saved X/Y responses. Test both supplied wirings at .4 in mirrored conflicts. Accept a unique match only. The rule is handwritten and sees the answer X or Y, never the intended role. The language model supplies the interpretation. Frozen override_field_s1 at density 1 supplies the motor response. Equal-input and duplicate-candidate tests abstained.

The .32 check was already familiar. On four fresh unequal conflicts from reset the outputs were zero at onset and +/- .2281 or +/- .3503 one tick later. Every selected board passed all four cases for its transmitted role. Seven of eight met the original request, repeating the .32 score. This is eight readings tested on the same pair of boards. The fixture supplied all alternative wirings, signs, timing, conflict rule and source mapping.

In role case 1-1-1 the eyes should yield to memory. Memory is X. The reader sent Y. With X at +.36 and Y at -.30 the chosen circuit returned -.2281, following the eyes. The other candidate returned +.3503. The near paraphrase in 0-1-1 sent X. This is a reason to challenge the interpretation independently before accepting the circuit. Both advisers limit the result to choosing between these supplied alternatives. No autonomous test generation or live validation. Eighteen tests passed with python -B -m unittest test_wiring_choice test_channel test_director test_intent test_triples.
