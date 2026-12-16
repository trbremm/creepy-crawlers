# What survived the handoff?

[Try the note](../../docs/volume/hive.html) · [Run the school](../../agent_shelf/communication/README.md) · [Raw replies](../../agent_shelf/communication/pilot/calls.jsonl) · [Scores](../../agent_shelf/communication/pilot/report.json)

Pip's record says 68 before and 82 after. The named note includes both. Asked four questions at once, the receiver says 68 for the starting value, YES for whether the time fell, NO for the unaffected finish and 76 for the missing weather. A constraint on answer format let all four strings through. A better sender alone cannot explain this error.

Local Qwen3 1.7B Q8, greedy, one checkpoint. Three numeric families with one record each for development, validation and transfer. Four late questions per record, always missing the last field in this small pilot. The larger generator also asks about present fields. Totals include all splits. Transfer has just three records. The eight paths reused identical calls, 125 actual for 153 logical and 12,855 actual input and output tokens. The pilot configuration was recorded after collection, before adding the two optional reread arms to the runner.

| Handoff | All numbers visible /9 | Correct /36 | Transfer /12 | Logical tokens |
|---|---:|---:|---:|---:|
| Prose | 9 | 9 | 2 | 1603 |
| Named | 9 | 8 | 2 | 1450 |
| Relative prompt | 5 | 12 | 2 | 2070 |
| Paired | 9 | 5 | 0 | 2695 |
| Original | 9 | 8 | 4 | 892 |
| Exact compact | 9 | 10 | 2 | 848 |
| Duplicate | 9 | 8 | 2 | 2184 |
| Shared | 9 | 5 | 1 | 2931 |

The exact compact control had the most correct answers per token. The relative prompt led in total hits and tied prose on transfer. All paired messages visibly contained the three numbers. This surface test cannot establish which subject each number described. Some messages were truncated at 48 generated tokens. The receiver got the questions together and a four-item grammar. Do not rank prompt architectures from nine synthetic records.

On saved replies the selector chose one paired template for each family using validation results. On transfer both the fixed and selected paths got 0/12. The shuffled control got 1/12. Reloading the selector produced the same choices. Nothing qualified. This tests the saved selector, with no second model execution after restart.

A separate deterministic exercise ran the perturbations, adaptive memory, three five-generation searches and three shadow assignments. None of the three reference searches passed the cost and accuracy gate. This is a wiring test. Neither live prompt evolution nor the open-ended research board has qualified.

Recheck with `python -B -m pandora communication verify agent_shelf/communication/pilot`. Next hold the note fixed and compare separate questions with the four-item reply. If errors persist when asking only for the finish, check the field binding before investing in more readers.
