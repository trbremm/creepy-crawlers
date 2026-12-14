## 2026-12-14 11:44 — How much drift can one inherited moire threshold tolerate


python volumes/moire_union.py, results/moire_union.txt and optimized replay
results/moire_union_fast.txt under volumes. Zero errors for 65536 subsets
x 256 pairs x 3 shifts. 2206 different truth tables, 8090 detector masks.
Integer minimum positive 100 at zero and 51 at quarter shifts, negative
max 0 and 16. Continuous minimum 50.25 at quarter. First positive tie
49/195 with continuous common phase, 49/192 on integer phases. Leakage
tie 49/96. Revisit the phase shelf's two rails. Can the two margins meet?
Predict best shared threshold lies between 16 and 50 and buys >1/3 step.
Find the exact first intersection of worst positive and negative envelopes.
Verify witnesses with direct stripe intersections and frozen masks, both
signs. A tie from distinct labels rules out any single light threshold.
No wider architecture or new tasks. Save volumes/results/moire_limit.txt.
