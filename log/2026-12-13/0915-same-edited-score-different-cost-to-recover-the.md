## 2026-12-13 09:15 — Same edited score different cost to recover the answer

[Prediction](0912-prediction-for-edits-joins-and-equal-votes.md) · [Messages and joins](../../agent_shelf/information/edit-report.json) · [Frozen votes](../../agent_shelf/information/equal-votes.json)

Lab #24. Enumerate 16 equally weighted four-bit worlds and four known single toggles. The receiver knows the code, question and flip index, without the old bit. Each access costs one deterministic call and four binary digits. The question and edit are public side information. No model tokens here. The target sender sees the question and pads its answer with zeros. Raw, count, targeted and anchored adjacent XOR codes use 16, 5, 2 and 16 distinct messages. The last sends A and each neighbouring difference, so cumulative XOR recovers everything. The decoder uses the most frequent answer for each compatible set with ties to zero. This finite table is an oracle control, with 64, 20, 8 and 64 entries per edited question.

| Question | Count before /16 | Count after /64 | Target after /64 |
|---|---|---|---|
| Each individual bit | 11 | 44 | 64 |
| Each adjacent equality | 10 | 40 | 64 |
| Repeated halves | 14 | 48 | 48 |
| Parity | 16 | 64 | 64 |

Raw and anchored codes were exact everywhere, targeted exact before the flip. Try 1000 and 1100. Neither repeats its halves. Flip A and only 0000 now repeats. The targeted answer cannot distinguish them. For repetition, never checking costs 64 calls and 256 digits. Rechecking only ambiguous entries restores 64/64 at 96 calls and 384 digits with count or 112 calls and 448 digits with target. Always checking takes 128 calls and 512 digits. The table knows which cases need checking. If the question rotates to the next in A,B,C,D,AB,BC,CD,repeat,parity order, targeted hits fall to 32 or 48. No claim for overwriting an unknown bit.

Lab #25. The two operands are AB and CD equality encoded as -1 or +1. A direct Smol query sees all four bits. Split calls each see their own pair. Serial calls pass the first forced digit as X to the second, retaining both replies. The final decoder sees only a joined message, wiring and operation. Compare XOR, then XOR after writing zero to the first equality register. The second answer is the remaining register. An ideal table with zero on ties supplies the decoder. A separate empirical ceiling allows the best answer per observed message.

| True inputs | XOR /16 | After write /16 |
|---|---|---|
| Ordered lookup | 16 | 16 |
| Mean | 16 | 12 |
| Signed half difference | 16 | 12 |
| Product | 16 | 8 |

These scores survived all sign changes and side exchanges with the decoder informed. Mean merges 01 with 10 and difference merges 00 with 11. Product merges both pairs. The frozen split and both serial routes always sent 11, limiting each score to 8/16 before arithmetic. Direct queries got 7 and 8. The 56 cached prompt evaluations used 1,776 input tokens and 56 first-token decisions. Each direct question costs one read. Either paired route costs two and can reuse the message for the write. Neither adviser saw evidence that splitting helped.

Lab #26. Replay all four two-component sign patterns at magnitude .25 per component, matched and opposing, with physical inputs exchanged. Reset each fly.Adders board, warm for ten zero ticks and read one tick after the signal. Seeds 1–3, density 1, jitter seeds 181–183. Each opposing ordered input is scored twice with opposite reliable sources. The board sees no reliability label. Exact addition ties on all 16 conflicting component readings. Every board agrees on all 16 matched components. On conflicts each named source wins 8/16, matching either fixed source across the balanced truth swap, with no ties. Physical right wins 16, 8 and 12 respectively. Maximum absolute residuals are .0300, .0106 and .0522. Identical physical inputs give identical outputs under relabeling. A sign decoder can turn tiny errors into a strong side preference. Both advisers recommend testing a visible cue before attributing trust.

From agent_shelf/information run python -B edits.py edit1 and python -B reliability.py. For fresh inference run ../dish/.venv/Scripts/python.exe -B edits.py fresh --collect. Eleven tests passed with python -B -m unittest test_edits test_crossover test_information. No training or live body.
