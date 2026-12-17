# What distinction does the question need?

Owner correction. No flow experiment, throw it away. I don't want contamination

Independent starting point 520f1895. Only the original question choice
and its [delayed consequence](1500-consequences.md) are in scope.
No transport hypothesis. Oppenheimer at this revision found the
prediction librarian (ordering matters). Lookup homomorphism entropy
energy found no direct shelf implementation. Use the SCHOOLS operation
test and the original paired priority genome as reference. No new
body, input, task, or reward. No biological interpretation.

Prediction before running. Removing the common offset in local scores
and eligibility should preserve choices and updates. Removing direction
or the index of the question should fail. Check the original two input
score pairs against the reduced port over seeds 189, 214, 237 and 259
including the weak boards, training, reversal and restart. Expect no
reply differences on these walks. Treat floating point near ties separately.

## The operation preserved

At each site and context keep d = score(original) - score(current).
Also keep e = pending(original) - pending(current) where an update
is pending. Leave geometry, the current question, the previous
question, inhibition and the context index unchanged. The two
stored values at each occupied score or pending address become one.
This does not halve the memory of the entire brain.

The map commutes with the following operations in real arithmetic.

* Compare. Choose original exactly when d > 0. Ties choose current.
* Wait. Multiply e by the same decay used on both components.
* Observe a reply y. Add (input_original - input_current) times y
  to e. Create the pending address even when that difference is zero.
* Receive a nonzero outcome r. For each pending address replace d
  by retention times d plus r times e. Clear pending addresses.
  An outcome of zero only clears them.

Subtracting the two component equations gives these updates directly.
Any equal shift of the two scores is invisible. This works because
the two alternatives share linear updates and only their ordering
controls expression. Separate clipping, component-specific decay or
readouts that inspect absolute scores would require a new check.

## What breaks the map

Consider scores (2,1) and (1,2). Their squared norms are both 5.
Normalize each pair to probabilities for a diagnostic. Both have
binary entropy about .9183 bits. The decisions are opposite. Neither
summary alone can preserve the required choice. An indexed cost
E(choice) = -score(choice) works via its signed difference. This is
decision cost, with no assumption that physical energy is involved.

There is also a measured address control. In the original balanced
probe every path and question pair occurs under both backgrounds.
Exchanging the two sensed backgrounds permutes the same set of
outputs. Any entropy of the unlabelled output histogram or summed
squared output is therefore identical. Against the unchanged demands
exact conflict successes fell from 5678 to 820 of 6912 in the saved
72-board evidence. The association between output and question matters.

A second collision occurs if a zero pending value is treated as absent.
With initial d = 1 a touched zero and a positive outcome leave .75,
while an untouched site keeps 1. Give both the next pending value
-.625 and a positive outcome. They reach -.0625 and +.125.
The same event now produces opposite decisions. This is an algebraic
counterexample on the update port, not a measured frequency in tissue.

## Replay

The reduced volume only reads its own local state. The reference
supplies replies to the common environment in the paired check.
All emitted dictionaries agreed over 157056 ticks. The maximum absolute
difference in projected scores or pending values was 1.34e-15 or
less. Exact arithmetic gives the identity above. Floating point need
not preserve order near ties. Original failures are preserved too.
This is representation equivalence on an isolated port, with no
claim to improved behavior or a general measure of intelligence.

    python -B -m pandora.contrast_school
    python -B -m unittest pandora.test_contrast_school pandora.test_priority_school pandora.test_valve_council pandora.test_branch_field pandora.test_branch_relay pandora.test_branch_valves

[Independent verification lead](../../debt/pool/2026-12-17-signed-differences-preserve-delayed-question.md)
