## 2026-12-13 08:35 — Two full bits through the hive can lose the entire relation


[Single prediction](0825-prediction-for-information-through-one-local.md) · [Early run](0827-single-reader-confuses-the-middle-bit-with-the.md) · [Pair prediction](0827-prediction-for-paired-readers-on-the-three-bit.md) · [Report](../../agent_shelf/information/report.json) · [Controls](../../agent_shelf/information/controls.json) · [Reproduction](../../agent_shelf/information/README.md)

Exhaustive uniform ABC. Local frozen SmolLM2-135M base and Qwen3 1.7B Q8. 119 Smol contexts in single1, then 20 Smol and 28 greedy Qwen calls in pair1. Each binary fact is read in its own context. Pair routes replay every possible two-bit message at each receiver, so route counts reuse calls. Different formats and scales preclude a general model ranking.

For print(B) with ABC order only tokens 5,11,17 change among 24 (one-based, ids 32 and 33). Three independent bits per 24 tokens. Only 2/112 populated Smol prompts had the correct digit as free top token. ABC B preferred >>> in all eight, with mean digit mass .122. Its forced bit was exactly C. The B contrast in the log odds remained +.157 against +.548 for C. At the final prompt position, the pure B term accounts for 15.9% of varying squared hidden vector length at the last output and C for 36.9%. These are input sensitivities, neither Shannon bits nor evidence the decoder uses all that variation. One cannot infer erasure inside the model from zero information in the binary choice. Reordering to put the requested variable last gave A 8/8 and B 6/8, improving on 7 and 4.

| Two fact messages | H(message) | Bits about XOR | Best possible /8 | Exact XOR /8 | Smol receiver /8 | Qwen receiver /8 |
|---|---:|---:|---:|---:|---:|---:|
| True A,B |2|1|8|8|6|8|
| Smol ABC |1.906|.156|5|3|4|3|
| Smol requested last |1.811|.311|6|6|5|6|
| Qwen |1.906|.656|7|7|6|7|
| Smol A, Qwen B |1.750|.500|6|6|6|6|
| Qwen A, Smol B |2|0|4|4|4|4|

The ceiling counts the majority target per identical message, an oracle on these eight rows. Qwen A plus Smol B sends A,C. Inputs 000 and 010 both send 00 and require opposite decisions. Whole-scene direct XOR was 6/8 Qwen and 4/8 Smol ABC. Agreement vote on both fields accepted 12/16 with 11 right and four ties. It supplied no advantage over Qwen alone at full coverage. On accurate inputs averaging A,B preserves 1.5 of the two operand bits and all of XOR. But 01 and 10 merge, so replacing A with zero and asking again fails. Test future operations before choosing compression. The next comparison should vary only which variable is read last across more labels. No claim beyond this cube.
