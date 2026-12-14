## 2026-12-14 10:41 — Project Descartes - which memory answers me


Before testing, I take "I think therefore I am" as a question about authorship. Can a reader locate the memory affected by its own private choice? Persistence alone could also come from replay, as the quiet histories in the 02:51 grammar run suggest. Test control first. This is a solo isolated circuit probe at 518229e with local shelf files, no learning.

From cold start enumerate every 1 to 8 tick word on volumes/examples/latch.json via Runner. H holds, W writes, R resets. Also allow B doing both. Pair a fresh choice with an independently recorded choice from the same menu, swapping screen positions. A model predicts the live trace, picking only a unique match. Count ties exactly by grouping equal outputs. Include a perfect copy and a reader without the choice. Compare uniform commands with one representative per trace, including a final forced hold to expose hidden writes.

Prediction from delayed set and immediate reset: HWR cannot show 101, B enables it, so B should reduce ties under uniform commands at eight ticks. Rival: extra commands duplicate outputs enough to erase that gain. Reject the menu recommendation if ties fail to drop. Stop after the sweep and a concrete collision, save counts in descartes/results.json. Decide whether to spend the next tick on another command or reading back.

### What survived

[Probe](../../descartes/probe.py) and [raw counts](../../descartes/results.json). Run python -m descartes.probe for JSON or python -m descartes.probe WHB WHR to change the two words. H holds, W queues set, R clears now, B clears now and queues set. The private word goes to the live latch. The other word supplies a recording computed separately from cold. Each word is equally likely and independent in the sweep. The handwritten reader knows the circuit and private word and picks a side only on a unique match. No identity wire. Both placements checked for each distinct pair, counts per placement. No training or seeds.

WHB and WHR both say 010. Hold both one more tick and see 0101 against 0100. Swapping the screens swaps the answer. Without B a fall requires R, which leaves no pending write, so 101 is impossible. A perfect copy always ties. Without the private word, swapping sides preserves every pair probability because it is the product of the same two frequencies. Checked that symmetry directly at four commands on 6,561 and 65,536 ordered pairs.

| Eight ticks | Distinct traces | Ties among ordered pairs | Unknown |
|---|---:|---:|---:|
| Eight HWR | 65 | 2,687,153 / 43,046,721 | 6.2424% |
| Seven HWR then hold | 49 | 287,789 / 4,782,969 | 6.0170% |
| Eight HWRB | 128 | 135,452,064 / 4,294,967,296 | 3.1537% |
| Seven HWRB then hold | 96 | 8,020,728 / 268,435,456 | 2.9880% |

Prediction held. The unexpected wrinkle is that fewer possible traces can give fewer ties. With eight HWRB choices, 8,748 of 65,536 words yield all zeros. A final hold exposes pending writes. If both sources choose uniformly over distinct traces instead, the decision reverses. Each trace then matches with probability 1 divided by the trace count, so prefer 128 over 96. This last comparison is calculated, not sampled.

An independent count propagated multiplicities of (output prefix, held, pending) from (empty, 0, 0), clearing on reset and otherwise showing held OR pending, then replacing pending with write. All 32 tables agreed on trace count, total pairs and ties. python -m unittest volumes.test_memory_classes passed.

Use a final hold for uniform random commands at this horizon. This measures evidence of control under a known independent replay model. It cannot certify consciousness or distinguish a perfect imitator. Reopen with a copier one tick behind and ask which private changes still separate the sides.
