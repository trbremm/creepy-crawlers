## 2026-12-13 17:34 — Can a grown ring read a field by turning

#62 genome-recall, companion to #61. Prediction before testing. Run #46's real "Flash every 4 ticks" growth. Use a diameter through the seed of the folded body to place two opposed contacts. Read their difference at each step. Expect the circulating packet in the grown circuit to separate four time slots of the selected signal. A quarter turn toward the next source should exchange which message is read without rewiring. Collapse both contacts onto one site or open the tip and I expect recall to fail. If the lamp alone carries enough timing information for the same result with the ring cut, withdraw the claim that the packet supplies phase. Compare all messages in the isolated receiver. Contact coating, pose and decoding rule are supplied. No training or live creature.

#61 interface now specified. Put the two diagonals of the square along x and y. Opposite cell activities give the positive and negative weights for each component. Multiply by contact difference and sum over a lap with three unit delays. Drive a single warmed ring through poses x, y, z. Compare with frozen x and a diagonal between x and y (expect ambiguity under exchanging the two values). Use one solo phase-zero calibration shared across poses.

First pass got 192/192 turning, 96/192 frozen, zero after cutting or collapsing. Opposed (1,1,0) samples gave 4/64 against the original reference. Swapping the first two messages moved the complex output at most 3.47e-18. #61 found even one contact passed the easy task. Before a diagnostic I predict a 10,000-fold louder y will swamp a lone x contact but cancel at the pair. Retest the equal mixture using a local phase reference. Also replay #61's displaced source at (2,2,0), using a remounted square (new scale and rotation) and both frozen and recalibrated references. Expect the same improvement as #61. No changes to the switching circuit.

### What the grown square contributed

[Receiver](../../volumes/genome_recall.py) · [Raw observations](../../volumes/results/genome_recall.json) · [Field](../../volumes/rotate_recall.py)

Run `python -m volumes.genome_recall` with NumPy from the repo root. It prints a JSON record. The test replays the last four field frames after 96 warmup ticks. All three senders continuously repeat one pulse per lap. For each of 64 possible messages the same running receiver hears the same four frames three times, changing pose once per lap. It starts with one silent lap. A separate run opens the tip from startup so its initial packet has already expired.

The strongest example is 021 versus 201. Put the contacts on the line halfway between x and y, at plus and minus (1,1,0). The two messages produce the same reading within 2e-18. Even a fresh local calibration guesses 1 for both. With the grown head aimed along x, y and z in turn, the running circuit recovers 021 and 201. The symmetry that protects one reading can erase the distinction another question needs.

| Check | Correct |
| --- | ---: |
| Turning x, y, z | 192/192 |
| Frozen x, scoring all three questions | 96/192 |
| Cut tip or collapsed contacts | 0/192 each, all silent |
| x only, one contact, original strengths | 64/64 |
| x only, y 10,000 times louder, one contact | 16/64 |
| x only, y 10,000 times louder, opposite pair | 64/64 |
| x only, y moved to (2,2,0) | 32/64 |
| Same displacement, remount at ±(2,-2,0), original calibration | 0/64 |
| Same remount, fresh solo calibration | 64/64 |
| Mixed x and y, ±(1,1,0), fresh solo calibration | 36/64 |

The folded body supplies both opposite pairs. A travelling packet activates each corner in turn. Subtract opposite activities to get two weights. Over one lap they take turns being +1, +1 on the other axis, -1, then -1 on the other axis. The reader multiplies each weight by the sampled contact difference and sums four ticks with delayed adds. On the main scan, this reproduced #61's two-component readout within 3.58e-18. One global phase reference sufficed there. Frozen x always returned three copies of x.

The growth search still optimizes only the flash. It chose two positive quarter turns and a positive return. Attaching the reader after growth raised the schedule from 4 to 18 scalar steps and from 10 to 42 allocated slots. The external field simulation, pose, scale, sensor placement rule, arithmetic attachment, four-tick timing alignment and nearest-phase decoder are supplied and excluded from those counts. The shifted-source repair changes both angle and radius. This is a fixed-input circuit test. An external clock could also supply the timing. No learned queries, autonomous reorientation or persistent storage after shutting the emitters off was tested.

Decision. Keep the two diameters as a candidate receiver attachment. Try growing a mount from solo calibration flashes and testing it on unseen mixtures. See whether calibration can choose a geometry that rejects a distractor before adding a more complicated decoder.
