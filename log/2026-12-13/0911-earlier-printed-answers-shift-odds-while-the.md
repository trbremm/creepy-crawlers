## 2026-12-13 09:11 — Earlier printed answers shift odds while the tape reader misses a correct head

[History prediction](0907-prediction-for-crossing-hive-assignments-and.md) · [Tape prediction](0908-prediction-for-restoring-the-tape-head.md) · [Raw prompts](../../agent_shelf/information/cross1/raw.json) · [Replay](../../agent_shelf/information/cross-report.json)

Lab #22 and #23. One frozen SmolLM2-135M on CUDA, float32 eager, 1,096 independent context evaluations with no cache or sampling. The 1,056 history prompts overlap. Forty tape prompts supply a lookup table reused across transitions. No new starts. From agent_shelf/information run python -B crossover.py cross1 for offline scoring or ../dish/.venv/Scripts/python.exe -B crossover.py fresh --collect for new inference. Eight tests passed with python -B -m unittest test_crossover test_information.

Try zero-based records 56 and 64. On 000 with earlier assignments 01 and ending 0, changing printed 01 to 10 flips the free and forced answer from 0 to 1. Log odds move from -.670 to +.046. The final question still asks for B. Across the four cells, printed is the mean change in log odds of 1 for 10 versus 01 at fixed assignment, averaged across both assignments and eight worlds. Assignment exchanges roles. Interaction compares matching with mismatching orders. B and C weight log odds by the corresponding signed bit.

| Prompt | Printed ending 0 / 1 | Assignment ending 0 / 1 | Printed after four comment pairs |
|---|---|---|---|
| Original | .304 / .333 | .070 / .160 | .381 / .368 |
| Renamed | .223 / .244 | -.015 / .090 | .287 / .282 |
| print(int(...)) | .194 / .285 | -.064 / .063 | .564 / .534 |

The blind specialist withdrew the recency prediction. At assignment 01 the extra 00 and 11 controls separate first and second printed effects, +.486 to +.574 and +.218 to +.295 immediately. Both are positive here. The earlier negative newest effect involved a different position and changed assignments too. Correct demonstration pairs raised B's coefficient by .064 to .149 immediately, yet all 192 immediate reworded main readings copied C under forced choice. Original digit mass rose from .122 empty to .612 with one 0 demo, .665 with 01 and .707 across the ending-0 immediate main block. Free empty continuation was >>>. Empty replay differed by at most .000018 log odds. Comments test distance within a prompt. Neither adviser sees evidence of lasting state.

The head sender got 8/8 forced. With the visible tape and sent, true or inverted head, indexed reads always gave 1, even reversing declaration order. On tape 01 with left head, exact lookup gives 0 and the first failure is the read. Writing 0 there and moving right gives the right next answer by coincidence. On 10 starting left, the first answer is right but the next fails. Both writes and the move use exact external rules. No hidden state crosses queries. Direct named reads gave 4/8 and 5/8 in forward and reversed declaration order. No free top token was a digit on these 40 prompts. Following the project objection, moving the supplied head right raised log odds on both 01 and 10 by .298 and .219 (.115 and .233 reversed). The sign should reverse for selection. This locates a failure after transmission within this format. Try varying the answer format before changing the sender.
