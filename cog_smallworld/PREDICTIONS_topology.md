# Topology test: predictions (written 2026-12-06 ~16:10 UTC, before any run; only a 2-episode timing check of the arm, discarded)

## Part 1: does the remaining gap to the shuffled sheet close? (cog_smallworld/smallworld.py, same recipe, seeds 0-2)
Known (9-exam mean, 3-seed means): ordered S0 0.191, NEAR (read-out moved) 0.141, random 2 links S1 0.134,
learned 2 links F2 0.120, shuffled V6 0.118.
- NEARS1: NEAR's moved read-out + the same 2 random long links as S1 (same seeds, same wiring).
- R40: the ordered sheet (S0) with 40 settles instead of 20 (the oldest input then arrives with 23 settles to spare, not 3).
Predictions:
- P-T1: NEARS1 <= 0.130 (closes at least half of the NEAR -> V6 gap). Reason: the long links add something beyond distance.
- P-T2: R40 <= 0.155 (closes at least half of the S0 -> V6 gap). Reason: the ordered sheet is short of time to compute, not only far.
- P-T3: neither beats the learned fold F2 (0.120) by more than 0.005.

## Part 2: which fly-style parts does the reach-feel-grab volume use? (walk/tentablate.py)
Lesions at run time, no retraining, on the 3 volumes after ES (tglue_es_{1,2,3}.pt), the same 100 test objects
(seed 31000), 16 and 24 segments. Intact held: 16 seg 60 / 61 / 54%, 24 seg 37 / 37 / 24%. One standard error is about 5 points.
Removed one at a time: hubs (one per 4 segments), long links (4 numbers on every 4th segment, gate ~0.3 after ES), the 4
broadcast transmitters, the eigen dial (set to 1); and all four together.
- P-A1: broadcast transmitters matter most: removing them costs >= 15 points held on 16 segments in at least 2 of 3 seeds.
- P-A2: hubs matter: >= 10 points on 16 segments, 2 of 3.
- P-A3: long links barely matter: <= 5 points on 16 segments, 2 of 3.
- P-A4: the eigen dial is a size knob: removing it costs <= 5 points on 16 segments, but costs more on 24 than on 16, 2 of 3.
- P-A5: removing all four drops held below 20% on 16 segments in all 3 seeds.
Caveat fixed in advance: a lesion without retraining shows what the trained arm relies on, not what the part would be
worth if the arm had been trained without it.
