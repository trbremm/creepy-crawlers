# Does the first contradiction decide what pressure remembers?

Prediction before simulation. [Prior cycles](0202-kraken-pressure-cycles.md) recovered 16 net answers in forward practice and 76 in reverse. The Historian [swap test](../2026-12-17/2157-swap-witness.md) requires witnesses that distinguish mechanisms. Reuse the identical probe partition and L231 bridge intervention. Pandora's storage-pressure task does not exercise neural pressure. No new learner.

Separate three binary factors in each of the three 16-port worlds. Crossings first or tree first, reverse tree or preserve it, reverse crossings or preserve them. Eight practice passes, persistent corruption and paired clean twins. Track both bridge pressures at block boundaries, frozen exams at each pass and the 193 untouched probes per seed. I expect the placement of the very first crossing block to dominate because repeating the tree first could saturate a false convention. Predict positive net advantage for crossings first in each of the four matched orderings. With both blocks forward, swap placement on only the first or only the last pass. Predict a bigger difference from standard forward practice after the first-only swap.

Follow-up after inspecting block boundaries. Seed 47 alone has a sign crossing on one bridge leaf at seven midpoints (some shared prefixes), then it vanishes. The first is only about +0.00246, so the positive outlet bias could do the work. Test the actual bridge at unit pulses just before and after each lesson in the first crossings-first forward pass. Compare a frozen fork venting only the two bridge memories at readout and a fork disabling only the outlet bias. Predict a transient true answer even without bias, lost on the first repeated corrupt bridge. Count when that happens and whether the same event occurs in 11 and 29. Keep all manipulations outside learning.

## Results

[Phone chart](../../kraken/results/grove-v1/blocks.png) and [raw checkpoints](../../kraken/results/grove-v1/blocks.json). The original 31 examples always ran first. During each subsequent pass the tree block contained the same 31 lessons including the persistent false bridge. The crossing block contained 16 distinct truthful links selected using the external cut. Each of three worlds contributed 193 untouched test pairs. Of 579 responses, 339 were initially wrong.

| Tree order | Crossing order | Net fixed with tree first | Net fixed with crossings first |
|---|---|---:|---:|
| Forward | Forward | 16 | 155 |
| Forward | Backward | 11 | 17 |
| Backward | Forward | 23 | 103 |
| Backward | Backward | 19 | 76 |

The aggregate direction survived all four orderings, with strong interaction and individual exceptions. Under forward internal order the change from 16 to 155 combines 85 versus 204 repairs with 69 versus 49 newly wrong. Net gains per seed moved from 13, 3, 0 to 63, 77, 15. Switching just the first pass yielded 25 total and just the last yielded 16. The first swap helped more than the last but explains little of the sustained advantage. Block placement also determines the last block sampled, and a single swap can put identical blocks back to back. Pressure saturation remains a hypothesis.

Every clean twin retained perfect probe accuracy. All 240 corrupted end-of-pass bridge checks still failed. Yet the first forward crossings-first pass in seed 47 briefly corrected (12,10) after truthful lesson 14 on (4,10). In a frozen fork with the 0.02 outlet bias disabled, the signal reached +0.022006. It stayed positive through 16 and fell to -0.989171 on the false bridge at lesson 17. Seeds 11 and 29 never corrected during that first pass. All three target signs were positive, so venting the bridge leaves left the bias alone giving the right sign. Inspecting only correctness would have missed that distinction. L228's ordered rhythm control suggested comparing the same evidence in another sequence. No rhythm decoder or conflict rule was supplied here.

This exploratory panel reuses development seeds and selected the short trace after noticing a pressure sign change. It tests an isolated pressure graph. No evidence yet of a transferable schedule or recognition of a false source. Next separate repeated boundary effects from early consolidation by shifting the same circular sequence, then comparing states after an identical practice suffix. Check whether the fragile reversal survives small timing or pressure perturbations.

Run from repository root with the archived cycles JSON. Both prior schedule corners match the original four checkpoints in each world. The second run reproduced all block measurements after adding trace collection. The optional plot uses Pillow and Windows Segoe UI.

    node cajal/grove.mjs kraken/results/grove-v1 blocks
    python cajal/grove_blocks_plot.py
