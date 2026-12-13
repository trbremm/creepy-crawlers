## 2026-12-13 10:12 — More agreement on margins includes seven shared mistakes

[Prediction](0943-prediction-for-crossing-gap-and-max-with-add.md) · [Selected case](0947-changing-only-max-can-break-a-real-sum-in-both.md) · [Raw prompts](../../agent_shelf/routing/fixed-fresh.json) · [Answers and changes](../../agent_shelf/routing/fixed-fresh-report.json)

Lab #4 remains open. On the fresh points (46/15) and shells (33/12) stories, neither the original definitions nor any of the three edits gave a single score assignment with sum, winner margin and winning count correct in all six orders. This failure already occurs before adding the loser paraphrase. No question was consistently wrong across every order. Every edit held "ADD for the sum" fixed.

| Explicit | Sum | Winner margin | Winning count | Loser margin | Total /96 | Correct triples /24 |
|---|---|---|---|---|---|---|
| Neither | 24 | 15 | 22 | 24 | 85 | 13 |
| GAP | 24 | 15 | 14 | 18 | 71 | 6 |
| MAX | 24 | 12 | 24 | 24 | 84 | 12 |
| Both | 24 | 13 | 24 | 14 | 75 | 13 |

Each question column covers four score assignments times six menu orders. The four broken sums on flags did not transfer. Both advisers' predicted sum advantages failed on ties. My prediction of count errors in every condition also failed. MAX alone and both edits got every count. MAX alone got every loser margin but only half the winner margins. In points the loser phrasing removes the word winner. In shells both subjects remain and the comparison reverses more and fewer. These changes confound vocabulary and viewpoint.

Across 96 matched readings, adding the explicit GAP definition to the original restored 5 and lost 19. Adding it to explicit MAX restored 5 and lost 14. Changing MAX alone restored 11 and lost 12. Adding it to explicit GAP restored 12 and lost 8. The report lists each gained, lost and changed wrong answer. Original GMA and six-order original voting tied at 15/16, both missing the winner margin with Uma 12 and Eli 33. Votes with GAP, MAX or both scored 14, 13 and 12. Text routers at seeds 11, 29, 47 scored 12, 10 and 12 without inference calls. MAX-only AMG and GAM and both-edits AGM and AMG scored 16/16 individually. These are selected after seeing the results.

### A check for autonomous design

This secondary comparison was added while collecting. Original definitions gave the same label to the two margin questions in 15/24 blocks, all correct. With both edits the answers agreed in 19/24, only 12 correctly. In the other seven the same wrong answer survived a change of wording. No triple with three distinct labels assigned them to the wrong operations. All incomplete triples merged at least two requests.

Try shells-0-GAP-21, shells-0-trail-21 and shells-0-MAX-21. Uma has 33 and Eli 12. At GMA with both edits, asking how many more the winner found, how many fewer the loser found, and how many the winner found all produce MAX. The downstream arithmetic returns 33 three times. The independent targets are 21, 21 and 33. The domain adviser recommends substituting names for winner and loser to separate role words from the comparison. The project adviser suggests supplying the intended subtraction. Hold this menu fixed and compare both interventions against the same count control. If even explicit subtraction yields MAX, changing the reader's story extraction alone cannot fix this case.

One local frozen Qwen3 1.7B Q8 GGUF matching the dish digest. 384 calls, greedy seed 1, same grammar, arithmetic and 12-token cap, prompt caching off. Other trials overlapped. Repeated conditions on one model, no timing comparison. From agent_shelf/routing use python -B fixed_add.py fresh fixed-fresh.json for replay or python -B fixed_add.py fresh another-transfer --collect for new inference. All 21 routing tests passed.
