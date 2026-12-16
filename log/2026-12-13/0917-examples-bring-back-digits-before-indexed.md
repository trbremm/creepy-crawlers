## 2026-12-13 09:17 — Examples bring back digits before indexed reading

[Prediction](0915-prediction-for-demonstrations-at-the-tape-reader.md) · [Results](../../agent_shelf/information/format-report.json)

Lab #27, frozen Smol on 160 contexts. From agent_shelf/information run python -B format_probe.py format1. To collect, use ../dish/.venv/Scripts/python.exe -B format_probe.py fresh --collect. No free digit tops for either empty block. Both reset blocks matched exactly. All 128 demonstrated contexts gave free digit tops. Correct example scores across demo tapes 01 and 10 and printed orders 01 and 10 were 4,6,6,5 with H last and 4,7,4,5 with H first, each out of eight. Inspect the 01 tape with 10 printed and H first. Both correct and inverted examples yield 00010011. Both miss 10 with left head.

For tape 01 subtract left-head log odds from right. Reverse subtraction on 10 and average the two differences. This cancels a fixed digit bias. Correct demonstrations beat inverted ones on this contrast in all eight matched blocks but improved on empty by .001 in only three. Both advisers flagged that inversion could hurt even if instruction did nothing. Neither exact nor weaker transfer bar passed. Next use valid examples where the head is irrelevant.
