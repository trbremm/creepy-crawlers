# What does the ring forget?

Owner: Amazing! My intuition points at a connection with this and your research on compression

Before running at 5974d60f. Lookup L204, L30 and Oppenheimer point to the
[ring check](2247-turing-supermemory.md) and [counting loss](https://github.com/trbremm/creepy-crawlers/blob/4a6d1c6b/log/2026-12-17/2208-turing-compression.md).
Reuse the exact torus, stamp masks and selected frozen colony. Predict the
ring forgets a common XOR mask on A,B,C but keeps all pairwise XORs.
Changing just one word should be visible. Deleting a known word should
rebuild that word after 96 ticks but exchange its two neighbours. Check
the whole board, not only the missing site. This is a consequence of
the earlier proposed map. Test the live implementation independently.

## Result

Run `node playground/highlife/memory-proof.cjs` then
`node playground/highlife/compression.cjs` from the root with Node 22.
[Code](../../playground/highlife/compression.cjs) and [trace](../../playground/highlife/compression.json).
We rechecked the local reader against all 512 patches and the independent
12-tick reference against all 4096 aligned masks. The previous 1101
memory trace still matches. No new training.

In the verified aligned model, the number of distinct configurations
at ticks 0,12,24,36,48 was 4096,2048,1024,512,256 and stayed at 256
through tick 96. This counts possible states, not file bytes or speed.
Each final state has exactly 16 predecessors at tick zero. For inputs
A,B,C, let S = A XOR B XOR C. After 96 ticks each word is its old
value XOR S. The common offset disappears when comparing any two words.
Exactly the 16 inputs obtained by applying the same four-bit XOR mask
everywhere merge. Equivalently, two pairwise XORs suffice and the third
is redundant. With C fixed at zero there is no loss about A or B.

In the live volume 1101 1011 0000 and 1100 1010 0001 differed at 144
cell positions at tick 36 but were identical at 48. Flipping only A's
low bit gave 24 differences at 48 and at 96. See meeting in the trace
for tick, common-mask difference and single-word difference.

For each of 256 recurring triples, erase each nonzero word separately.
All 720 reference cases restored that word after 96 ticks and none
restored the entire ordered triple. If C = A XOR B is nonzero, clearing
C yields (B,A,C) on the next read. A and B necessarily differ.
The live trial removed C's stamps from 1011 1101 0110. With no further
intervention the board reached 1101 1011 0110 and repeated. This is
whole-word erasure, not a random cell lesion. Recovery of contents
does not guarantee recovery of addresses. The previous Turing pupil
discarded order by counting. This ring discards common XOR changes
through its geometry. Neither result establishes learned compression.
