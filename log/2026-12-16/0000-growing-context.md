# What did the next prompt inherit?

[Grow a context](../../agent_shelf/communication/README.md) · [Saved observations](../../agent_shelf/communication/first_growth)

For this trial, “moss” means the After value. Qwen3 1.7B Q8 received two examples, each followed by a verified number and a request to write a working rule. The greedy model chose subtraction. It repeated that rule even when its arithmetic contradicted the feedback.

The parent saved 300 cached tokens. On Before 61 and After 89 the next response began with 28. A fresh server restored 300 tokens and reused all 300. Its response was identical. Rebuilding the prompt from text with zero cached tokens also reproduced it. An empty history gave 47. The cache carried the past efficiently. We found no evidence of extra knowledge beyond the transcript.

## Two children

Both children started at the same saved slot. Both answered 28 on the same third example. One saw the number 89 alone. The other saw 89 and a correction explaining the word. The fourth question supplied 92 before and 31 after.

| History | First number | Rest of reply |
|---|---:|---|
| Number alone | 61 | Subtract the smaller number |
| Explicit correction | 31 | Copy After directly |
| Fresh context | 12 | No explanation |
| Correct examples alone | 31 | No explanation |
| Explicit correction with rule turns removed | 31 | Subtract the smaller number |
| Corrected transcript rebuilt | 31 | Copy After directly |

Both children added text to a number-only request. The strict answer check rejects both. With rule turns removed, the correct number and the wrong explanation coexist. The examples-only control gave the cleanest answer. The explicit correction came from the experimenter. Nothing here establishes independent discovery of the meaning or an advantage for self-instructions.

One checkpoint, one invented word and one pair of branches. The numeric child was probed after restoring its own snapshot. The corrected child was probed immediately after growth and again with the transcript rebuilt. The earlier parent probes used the rule-removal control only. Their archived label was updated to match the final runner. The text checkpoints travel with the project. Native slot files stay local.

Next keep the example fixed, vary just the inherited rule and test unfamiliar labels. Look for an answer that follows a changed rule even when the visible numbers and verified feedback stay fixed.
