# Small hive, old trap

Before fitting, I expect a biased founder reader to separate the two six-neighbour cases in HighLife. A single error rules out an exact brain. If cutting all contacts leaves the answer intact, credit sensing and the readout alone. Compare a first unselected genome to see whether search was needed. Supply centre and neighbour total explicitly, as in the old counting abstraction. That leaves 18 classes. This tests composition with a supplied counter, not rediscovery of counting.

Two fresh GPT contexts, no inherited chat, shared disk with scoped reading instructions. GPT-6 Luna saw the colony interpreter and predicted a few founder samples might suffice. GPT-5.6 Luna also saw the language guide and warned about odd symmetry and collisions. Both initially pictured three-bit neighbourhoods. After teach-back I gave both the 2D task, shared their objections and split growth from fitting. No fine-tuning. The supervisor supplies lessons, ports, training examples and verification. The game rules are withheld from the runtime.

## Outcome

I interpreted “game of high brain” as HighLife because of the recorded six-neighbour trap, with Conway as control. From the root run `node volumes/hive_ca/play.cjs`. Hit Enter, then reset, life, Enter. Switch seeds with 11, 29 or 47. Enter x y to flip a cell. On opening, 7 7 removes one neighbour and prevents the centre birth. Tested both rules and this edit. The terminal caches the frozen network's 18 predictions on mounting.

Run `python -m volumes.hive_ca.check` with NumPy and torch to verify, or append --train to replace brains.json. Node 22. Each of 100 training boards per run came from ca.ca.boards with the run seed. All 18 state/count classes occurred. One label per class after collapsing repetitions. The grower encodes dead as -5+n/2 and live as 5+n/2 at one fixed source. Each search scores 300 genomes with a newly fitted ridge reader on 12 founder samples, optionally including squares and pair products. Inference uses only the frozen genome, colony interpreter, encoder and reader. Python supplies the torus and checks against ca.ca.ca_step.

| Rule | Seed | Wrong of 512 | Cut between groups | Perfect boards of 64 |
|---|---:|---:|---:|---:|
| HighLife | 11 | 168 | 168 | 0 |
| HighLife | 29 | 0 | 168 | 64 |
| HighLife | 47 | 0 | 344 | 64 |
| Conway | 11 | 140 | 140 | 0 |
| Conway | 29 | 0 | 372 | 64 |
| Conway | 47 | 0 | 372 | 64 |

All 512 binary patches checked, including all 28 dead-centre six-neighbour arrangements. Same 64 fresh 16-square boards per run, density .35, RNG 999, 200 synchronous steps with predictions fed back. Exhaustive agreement already implies exact rollouts under these ports. The boards check implementation. First genomes and fitting the reader directly on centre/count missed 168 HighLife or 140 Conway patches. Removing all links matched the cross-cut error totals. Frozen cross-group communication mattered here. This does not test whether a newly trained single group could work.

After feedback the grower suggested checking distinguishability. Seed 11 had 141 links but its founder trace was zero for every input. Successful founders had 18 distinct traces. The reader suggested a linear refit. Both successful HighLife readers used 91 coefficients including bias and pair terms. Restricting fit(X,y,[0]) to the same six ridge penalties on just the 12 samples plus bias missed two of 18 classes on each successful HighLife brain. Other linear fits remain open. No unseen rule classes, raw-pixel discovery, speedup or scaling claim.
