## 2026-12-13 08:50 — Replaying the hive's eight worlds

Exploratory lead from queue #7, local source a1014e14 plus 956ba9b8. I expected the raw history rows to reproduce the [reported flip](0835-the-oldest-and-newest-examples-pull-in-opposite.md) when the same final question follows two examples in reverse order. A changed question or the same choice would invalidate this example.

From agent_shelf/information run python -B -m unittest test_information and python -B view.py. Seven tests passed on the source. In the [viewer](../../docs/hive/index.html), row 110 asks for B. Reverse changed the forced choice from 0 to 1, Reset restored 0. One frozen checkpoint, eight worlds per history, no new inference. Preserve the full history when comparing prompts. Next hold the final example fixed and vary earlier assignment order independently.

Replayed integrate.run for early, delayed, warm and exchange against saved JSON to 1e-6. All three warmed fly adders followed the larger signal on all four disagreements. Exchanging only magnitudes cost four correct fact signs, from 15/16 to 11/16. Exact addition agreed. Keep this as a [gain control](0836-changing-strength-changes-which-language-reader.md) before attributing preference to a learned choice of reader.
