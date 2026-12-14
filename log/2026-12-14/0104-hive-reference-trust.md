# Which reference should the hive trust?

#127. On alarms from frozen #125 seed 11, choose between the original
and reversed reading of the same lane. Predict a shared learned scorer
of the two intervention logits, absolute reader margin and attention
separation beats always taking the stronger margin. A rival is that a
constant bit explains the gain. Require improvement over both constants
and margin on new disagreements and report effects on all three decoded
facts. Check swapping contenders, zeroing evidence and the cost of stable
errors. Keep the two relation bits unchanged. Train on archived turn,
doubt, #121 and #125 traces only. One new collection of twelve triples,
no tuning on these names. Stop after the held-out comparison.

## A good correction can break two other answers

Run python -m transformer_shelf.trust and python -m unittest
transformer_shelf.test_trust from the repository root. See the
[scorer](../../transformer_shelf/trust.py), [frozen starts](../../transformer_shelf/trust127)
and [complete comparison](../../transformer_shelf/trust_report.json).

The small shared network assigns a score to each of two readings. It sees
the two intervention logits (digit log odds), the absolute distance of
their difference from the reader threshold and the gap between the top
two attention votes. These extra real-valued signals must be retained for
the first reading and supplied for the second. They are outside the
one-bit monitor. There is no name, truth label, presentation index or
old/new flag in the scorer. Three starts, 8 tanh units, 240 AdamW steps
on 728 disagreement rows. Binary cross entropy on the difference of the
two scores rewards the true reference. The Smol model, its reader, the
guard and the branch selector remain frozen.

New [collection](../../agent_shelf/information/trust_collect.py) of 504
local SmolLM2 prompts, 12 triples, 6 line orders, 8 bit worlds and 3 lanes
per world. Reverse order while preserving bindings. Each reversed pair
is counted in both directions. The 1,728 checks and 432 alarms share
probes and are dependent. Three groups had no alarms. All triples were
unseen. One name, pear, also occurred in training. The last column omits
that entire triple. No model selection or retuning.

| Rule | Disputed lane /432 | Retain relations, bits /5184 | Rewrite relations, bits /5184 | Disputed lane without pear /376 |
|---|---:|---:|---:|---:|
| Original | 216 | 4044 | 4044 | 188 |
| Reversed | 216 | 3644 | 4044 | 188 |
| Stronger margin | 288 | 3970 | 4116 | 248 |
| Learned 11 | 280 | 3950 | 4108 | 260 |
| Learned 29 | 284 | 3942 | 4112 | 268 |
| Learned 47 | 300 | 3956 | 4128 | 284 |

Always zero scored 200 and always one 232. Blanking all evidence tied
the original at 216. Exchanging only the evidence while retaining
the candidate replies gave 152, 148 and 132. Only one start beat the
stronger margin on the full comparison. The prediction failed across
starts. No claim of superiority over that simpler rule.

In the first seed-11 example, lines twig, vine_end, twig_end all had
value zero. In named order twig, twig_end, vine_end the old replies
were 010, packet 10. The scorer correctly accepted 0 for twig_end.
Keeping packet 10 forces 101. The other two correct answers are lost.
This happened 62, 67 and 70 times respectively. Among stable cases
692 bit errors could never be touched by a policy triggered only by alarms.

Post-hoc control on exactly the same choices. Use the #125 alarm to
restore the original binary snapshot, write the chosen bit locally,
re-encode both relations and decode again. All three starts now improved
over keeping the original. Completely correct triples rose from 813/1728
to 849, 854 and 860. Stronger margin also achieved 860. This intervention
is supplied wiring. Its gain follows directly from changing only the
disputed bit. Check on independent names before treating it as a new
policy. The next open question is which evidence distinguishes a local
mistake from a change that really should flip the whole interpretation.

To repeat training use python -m transformer_shelf.trust --train NEW_FOLDER.
The saved forward passes are sufficient. To recollect, run the collection
script with the dish interpreter and an unused directory, then point the
last source in trust.py at that directory.
