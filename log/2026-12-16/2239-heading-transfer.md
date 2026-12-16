## 2026-12-16 22:39 — Can a learned heading become a starting heading?

Prediction before running. Composability and intervenability. Lookup suggested L220.
Reuse the newborn command law from [#428](https://github.com/trbremm/creepy-crawlers/commit/5a8962b2)
and the dent worker integrated in [#430](https://github.com/trbremm/creepy-crawlers/commit/2a41a8fc)
on top of [#426](https://github.com/trbremm/creepy-crawlers/commit/9a4c1f05).
The open dent study overlaps this baseline. Count its histories once.

If the locations of reversed springs carry the settled preference, a fresh state
with only those signs should reproduce the experienced command within 1 degree
after 120 s quiet on all 24 push bearings. Shuffling signs at equal count should
miss by over 30 degrees on median. Predict the transplant independently by
reordering bond ends in the newborn law (max error below .01 degree).
Compare 20 s and 120 s, and remove ring input to isolate any remaining discrepancy.

Follow-up prediction after the first run. The maximum error was 1.284° and
survived cutting rings (1.298°). Lookup for activity and heading found no match.
At the next quiet sample, exchanging only the frozen part's activity between
the fresh and trained states should exchange most of the residual. Expect
less than .01° error with rings off. Compare input and command separately.

### What transferred

Run `python frankenbolt-dents/transfer.py` from the root. [Rows](../../frankenbolt-dents/transfer.json)
give clockwise degrees, zero-based reversed bond indices and next inputs
(trained then fresh). One standard seam board, birth 0, fixed velocity replay,
no hive, no body feedback. Rest 2 s, push at 5 cm/s for 4 s at each bearing
0 through 345° by 15°, then rest. Copy the 20 s sign map into a fresh birth,
freeze writes and let it settle 6 s. Endpoint signs at 120 s matched those at
20 s. Use shortest circular distances. One deterministic shuffle per bearing.

| Comparison with experienced command | Median error | Maximum |
|---|---:|---:|
| Signs only, 20 s quiet | 0.739° | 1.179° |
| Signs only, 120 s quiet | 0.790° | 1.2842° |
| Equal count shuffled, 120 s | 72.252° | 177.695° |
| All signs reset, 120 s | 84.099° | 176.572° |

The 1° prediction failed on 10/24. For a 0° push the experienced command
was 163.193°, the copy 164.377°, the reset 323.297°. Reversing the corresponding
bond endpoints in the newborn calculation predicted the **copy** within
2e-10° across both arms. The geometry explains why location matters.

For the next 100 ms tick, keep each recipient's input path and exchange only
activity. With rings, maximum error against the activity donor fell from
1.2833° to 0.3785° (fresh recipient) and 0.3750° (trained recipient).
Without rings, maximum input distance was 3.4e-12 or less, yet commands
differed by up to 1.297°. Both swaps followed the donor within 4e-10°.
This isolates a second state variable at the readout. The ring cut ran
throughout training and changed 12/24 sign maps, so cross-arm differences
cannot measure the ring contribution alone. Next cut only at readout.

Lead on one body. Recipient age also differs. This does not establish a
durable activity memory, genetic inheritance or transfer to free rolling.
The standard Mendel grow path worked here despite the older heading note.
The separate shared-air and Cajal studies concern voice signals and offer
no independent test of this motor result.
