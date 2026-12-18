# Can a touch leave an address after the pulse learns?

Before running at ef081b005. Follow the open memory question in the Kraken rhythm handoff. Einstein owns the independent clock question. Lookup L231, the touch donor tapes and the pulse control suggest separating storage from readout. Reuse the validated rhythm genome, saved digests and 12-scene protocol. No change to the animal.

Predict the site with the greatest rest change versus an untouched copy will locate a simulated tap better with learned feedback than with exploration alone after one second of identical sensory replay. Count a tie or no change as failure. Also transplant only the retained rest map into a common recipient. Compare touching the future target side versus the opposite side. Expect some motor difference, uncertain whether contact timing improves. A displaced map without a useful motor effect would leave the link open. The tap is supplied on a receptor, no physical displacement. Separate fixed sensory replay from the fresh live reach.

## Controls and readout

Run `node kraken/touch_memory.mjs kraken/results/rhythm-v1 i` for i = 0, 1, 2 and `python kraken/touch_memory_report.py` from the root (Node and NumPy). Each branch regenerates the 56 s swim and must match its archived SHA-256 state. The first attempt omitted the time-varying reward level during sensory replay. The blank replay failed its equality check. Supplying the recorded level fixed that. A one-food reach also leaked its food count into the following eight-food control and failed the hash. Reset that setting on each birth. Only use the complete reruns.

After each swim, record another 70 sensory samples and the reward level before each step. Restore the same complete state for each arm or no touch. Hold that tip's binary touch receptor high for the first 20 steps with no added pressure. All other inputs match the recorded tape. Compare material rest maps at release and after 50 more steps. Require blank replay to match all 256 final resting offsets exactly. Pick the lobe with largest Euclidean change from that blank across its 32 cells. Count scores below 1e-12 and exact ties as misses. This externally supplied comparison has privileged access to a twin.

After seeing 19/24 on the delayed learning arm, added a harder check. For a test layout, average raw resting maps by touched arm across the other two layouts. Classify each test map by the nearest of those eight templates, withholding both the blank and the layout from training. Predictions are exploratory. Failure of this particular reader does not establish that the address is absent.

For each of two earlier food placements near arms 2 and 7, make two new bodies with the same learned echoes from the original swim (zero in exploration controls). Disable exploration and further echo learning. Set both temporary bend and resting offset to the donor rest after one second. All other states are identical. Use the same-side and opposite-side maps and measure first touch index, longest streak and root mean square torque gap across 64 joints at every step. In layout zero repeat with both maps replaced by blank and assert identical traces. This is a material transplant, not natural recall. The receiver has never been trained to use touch history for a particular choice.

Follow-up after seeing 9/24 learned and 6/24 exploration on the raw one-map readout. A few wrong guesses dominate each held layout. Predict that a common template across homologous lobes, subtracting the within-map mean across lobes, will recover more of the address. Fit a shared touched-minus-untouched contrast from other layouts only. Rotate the test lobe indices without relabelling as an address control. This follow-up reuses the same evidence.

## What survived

All six 56 s state hashes and blank resting maps matched. No background tip contact occurred during the write. See kraken/results/touch-memory-{0,1,2}.json and touch-memory-report.json. No decoder influences the animal. Scores count correctly identified arms across three layouts times eight alternative touches. These share starting states and are not 24 independent animals.

| External reader | Learning at release | Exploration at release | Learning after 1 s | Exploration after 1 s |
|---|---:|---:|---:|---:|
| Largest change versus blank | 24 | 24 | 19 | 15 |
| Single map, whole templates | 23 | 23 | 9 | 6 |
| Single map, common lobe contrast | 24 | 24 | 17 | 19 |
| Same contrast with address shifted by one | 0 | 0 | 2 | 1 |

The shared reader estimates one 32-cell direction from the two training layouts. It scores all lobes using the same dot product and picks the largest. Subtracting the same within-map vector changes all scores equally, so this does not isolate a benefit from centring. Performance varied sharply across layouts (6/3/8 with learning, 7/4/8 without). The advantage of learning reverses with reader choice. More room to write is not yet evidence for better recall.

The same-side and opposite-side maps led to nonzero joint differences in all 12 paired reaches. Peak per-step RMS gaps ranged from .0000133 to .00327. The first step was identical. All pairs matched on first contact and longest streak. For the learned copies this meant index 21 with 99 ticks on arm-side 2 and index 26 with 94 ticks on arm-side 7. Both passes with the blank map reproduced the same commands in the erasure control. Detectability is not evidence that the animal uses this history to choose a reach. Test two equally reachable morsels and counterbalance the touch side in new layouts before claiming a preference.
