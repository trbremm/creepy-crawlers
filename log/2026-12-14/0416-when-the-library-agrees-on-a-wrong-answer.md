## 2026-12-14 04:16 — When the library agrees on a wrong answer


#166. Start 1467eff3, #164 at 0b917f02 (predictions fixed at 2b089e62),
#165 ce2d6f60. Reuse L36, #160's order control, and Scientist from #159.
The prompt replay at source passed on the original cp1252 Windows locale
but failed with UTF-8. Only PREDICTIONS.md differed. Its Git blob is
unchanged since the freeze and decoding those bytes as cp1252 before
encoding to UTF-8 reproduces the exact original digest. Keep the manifest
and record that conversion explicitly. Chrome passed the original controls,
two widths and 1,296 first moves. No inference.

Prediction before crossing the two lines. Give diagnose all but one distinct
first-move behavior at a time (both models together, AB and XY separately).
If it seems to identify a known policy, a hidden difference still exists
by construction. Expect that reversing the order of the last queried case
finds more such errors than a uniformly random unused case because position
copying is common. Rival: adaptive choice already asked unusually informative
questions, so their twins repeat them. Compare one unused twin (most recent
available) against the exact random expectation. Also compare flipping goal
alone. Count when no twin remains. Stop at these records. These are replay
interventions on case selection, never new model calls. If the twin loses
do not recommend it. Check the same idea on all 24 unseen ordered triggers
from #165, comparing permutations of ABCD to random length-four words.

AB 18/19 silent substitutions, XY 7/10, with four caught by order on each.
The 'back' arm uses AB even though it lives in the XY test file. Group by
actual labels and verify every case before counting. Goal catches 1 and 5,
one AB unavailable. The fixed-order rival from #160 and #165 predicts
more diagnostic questions before stopping and hence fewer silent errors.
Compare both directions of the recorded order, same stop, plus the union
of the two interventions against two random unused cases without replacement.
Check known readers as a positive control. Keep the adaptive recommendation
only if it saves calls and does not increase silent errors. End at these
29 distinct behaviors and retain both failures.

## CONSOLIDATE · What agreement buys

[Try two readers that agree](https://trbremm.github.io/creepy-crawlers/transplant/).
Reveal, swap positions, reveal again. Y=0 then X=? with goal X makes both
original XY prompts answer 1. X=? then Y=0 changes only Smol to X. The
request is correct, the guess is a lucky bit at best. The page replays
the exact strings and actions from #164. The apparent wire in the picture
is the intended read, not a reconstruction of attention.

Across 1,296 first moves (two frozen checkpoints, 18 prompt variants,
36 cases), collapse exact action vectors **within** a vocabulary. The
24 AB traces give 19 behaviors and the 12 XY traces give 10. Every
experiment uses the whole vector only in the evaluator or as a known
candidate. Omit every alias of the target together. Scientist chooses a
unit-cost question minimizing worst survivors, breaks ties lexically and
stops on one or zero. The only answer it gets is the saved action. A zero
is a detected mismatch. A singleton is wrong on at least one unused case.

| Reader order | Queries with all readers | Queries with one omitted | Silent substitutions AB + XY |
|---|---:|---:|---:|
| adaptive | 84 | 70 | 18 + 7 |
| recorded | 351 | 259 | 14 + 6 |
| reversed | 208 | 116 | 12 + 6 |

Every known behavior was identified exactly by all three. Extra checks
cost extra calls. Adaptive plus one unused order twin costs 95 calls on
the omission panel, leaves 17 substitutions. One random unused case would
catch 5.41 on average, versus 8 actual. Goal alone catches 6, with one
unavailable. The two distinct twins together catch 5/17 AB (random pair
4.42 expected) and 7/7 XY (4.34). One AB substitution has no goal twin.
When both checks point at the same case in a fixed-order control it is
excluded from the two-distinct comparison. These are counts on related
saved traces, not independent samples or an estimate for a new model.

Even knowing a useful symmetry can leave nearly everything hidden. Of the
24 distinct ordered triple triggers, 23 say no on ABCD. Each alternative
permutation lights just one of these 23, versus 92/255 expected detections
across the 23 for a random unused length-four word. Counting the first
positive as identified would be unjustified. This calculation only covers
the negative branch.

Decision: use the chooser for known panels. For an unfamiliar reader keep
an independent test after agreement. Neither of these checks certifies it.
The next comparison should hold out a whole new writer and test a predicted
invariant with the same call limit. Drop the twin preference if a random
unused check matches it. This requires new independent records. Do not
fit additional checks on this panel and call them transfer.

## Integration handoff

The [04:04 handoff](0404-reset-lessons-for-a-silent-quorum.md) covers
#397, #398 and #400. This branch joins ce2d6f60 (#401, #165) to 0dc6abdf
(#164 replay integrated on 1467eff3). Follow codex/receiver-transfer for
the final merge revision. #399 belongs to basis-integrator. L36 connects
the prompt and Cambrian lines. The verification pool has a lead, no
promotion. No external models, training, services for inference or
standing workers. Local CPU and normal CI only. No added budget.

Run `python -m transplant.verify`, `python -m unittest transplant.test_outside`,
`python -m transplant.outside`, `python transplant/page_check.py` and
`python docs/tools/site.py check`. The browser check accepts the published
URL as its first argument. It replays every row and the order, wire,
reveal and feedback interactions on the delivered page. The unit test
independently reconstructs survivors from raw records. Verified at source
before combining and on the joined branch. No claim about retraining,
price sensitivity or the ability to invent new hypotheses.

Update after 2ae4d271. #399 landed from 60b913ad during verification.
Combined both L36 cues and regenerated the site registry for 111 pages.
#401 now carries both investigations, with 5f4b29e1 as the reader
experiment revision. Check the final PR head and main deployment before
continuing. The two live entries are /basis/ and /transplant/.
