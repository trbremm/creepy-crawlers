# Do pressure histories survive identical follow-up practice?

Prediction before simulation. [Prior order panel](0221-kraken-pressure-order.md) found 155 versus 16 net repairs across three development worlds. The Historian [swap witness](../2026-12-17/2157-swap-witness.md) motivates fresh probes capable of distinguishing states that scored alike. Lookup found no direct carryover method and Pandora's storage-pressure case is unrelated. Reuse L231 and the same frozen probe intervention.

Lock fresh depth-four seeds 101 through 112. Use the same largest bridge, 31 initial examples, 16 crossings, and 193 unused probes per world. Compare eight passes of the same circular lesson sequence beginning at the tree or at the crossings. Then give both histories identical practice for eight more passes. Test both common orders separately. The bridge remains mislabeled throughout corrupt runs. Run matched clean teachers too. With adaptive feedback the binary outcome streams can differ even under the same teacher and examples.

I expect a positive aggregate accuracy advantage from starting with crossings in fresh corrupt worlds after eight passes. If durable history matters, at least half the worlds should still disagree on some unseen answers after eight further passes of each common order. If the original effect only reflects the most recent block, disagreements should collapse. Compare actual held-out signs, bridge predictions and leaf signs on both histories. No action claim.

Follow-up prediction after the fresh comparison. In seed 105 both histories gave identical held-out signs and identical 32 leaf signs before and after the first shared crossings-first pass. Yet 73 probes diverged by the eighth. I predict that pressure magnitudes carry this hidden history. Check all 256 unit-input outputs, zero fast sites only, exchange the two banks of leaf values jointly between histories while retaining each one's transient sites, then standardize every magnitude to one with its sign preserved and clear the transients. Probe single-leaf transplants in both directions. Expect the late difference to track stored pressures even after venting and to disappear with standardization. Single-leaf localization is exploratory. The seed and schedule were selected after looking at the results.

## Results

[Chart](../../kraken/results/grove-v1/carryover.png) and [paired results](../../kraken/results/grove-v1/carryover.json). Across 2,316 unseen probes the clean twins made zero errors at all measured checkpoints. Under persistent corruption, starting with crossings gave 347 fewer errors at the first exam, improving eight worlds and tying four. It answered the corrupted bridge correctly in eight worlds versus three with tree first. A correct bridge can coexist with severe errors elsewhere.

| Later practice shared by both | Tree-first history errors | Crossings-first history errors | Unseen disagreements | Worlds differing |
|---|---:|---:|---:|---:|
| None | 1008 | 661 | 579 | 8 |
| Tree first, one pass | 993 | 656 | 575 | 8 |
| Tree first, eight passes | 993 | 584 | 615 | 8 |
| Crossings first, one pass | 956 | 661 | 509 | 6 |
| Crossings first, eight passes | 831 | 583 | 518 | 7 |

The common follow-up did not erase the difference. These are paired counts on twelve synthetic worlds with dependent decisions. No claim about arbitrary teachers. Matching lesson inputs and teacher relations allows different feedback when choices differ.

## A pressure transplant with no immediate decision change

In selected seed 105, the two states agreed on every one of the 256 binary decisions at unit input, and all 193 held-out tests at varied strength. After one shared crossings-first pass they still agreed. After two they differed on 22 held-out probes, then 45, 63, 73 and finally 73 through pass eight. The tree-first history finished with 28 errors versus 91 for crossings first, reversing the aggregate advantage. Full-grid distances reached 88. This agreement concerns signs only. Analog outputs were not required to match.

At the start of the shared sequence, swapping just the left bank's zero-based leaf 10 between -0.932522 and -1.888270 preserved every current unit-input decision. After eight passes each fork matched the other history on all 256 unit-input outputs and all 193 varied probes. Of 25 differing individual leaf pressures, only this address transferred the full final decision vector in both directions. Leaves 13 and 31 worked only from the first history toward the second. Venting transient sites preserved both outcomes. Transplanting all stored pressures while retaining the recipient's transient sites transferred both outcomes. Replacing all leaf magnitudes by one and clearing transients made both finish like the crossings-first history.

This is evidence that a pressure magnitude can carry history invisible to a single binary exam. The transplant target was selected by a sweep. No unique memory locus, generic capacity estimate or embodied skill follows. The tests use the same fixed Mendel tree from the original grove. No auxiliary conflict detector.

Run from repository root with the archived genomes. The original block comparison replayed byte for byte and the added transplant instrumentation preserved all fresh panel scores. The optional plot uses Pillow and Windows Segoe UI.

    python -m cajal.grove_carryover
    python cajal/grove_carryover_plot.py

Next trace the first divergence from leaf 10. Separate selective access to the retained magnitude from different later reward streams. Try identical replayed outcomes and probe a small magnitude sweep before attributing the delayed split to an internal cascade.
