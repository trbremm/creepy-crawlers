## 2026-12-11 09:39 — Shared downward router school and socket reach limits

Ran `python ribbon/tree/router_school.py ribbon/tree/results/router_school_20261211.json --replay docs/volume/router_school_replay.js`,
then `python ribbon/tree/router_school.py ribbon/tree/results/router_mixed_reach_20261211.json --mixed-reach`.
All arms used 800 Adam steps, seeds 1–3, three placements and four emitter
densities at training. The shared gate, filter radius and receiver gains are
the only trained parameters. The supervision is one-tick propagation,
with independent states and address bits at the internal nodes. Board
tests run the continuous outputs recurrently and score thresholded leaves.

At full socket reach, all 36 curved model/size/density combinations
passed. At 128 leaves that is 1,536 fresh reads and 6,144 live changes,
with four changes per address and independently varied off-path bits
during the change. Every curved seed passed all 56 ordered changes at
eight leaves and all four densities. At 1× and eight leaves, the three
flat seeds got 0, 6, and 0 fresh addresses right. At 128 leaves they got
zero at every density.

Freezing the full-reach models and shortening the sockets to 75% yielded
0, 120 and 83 correct fresh addresses out of 128 at 1×. Training at 75%,
87.5% and full reach recovered 12/12 exact model/density combinations at
75%, while preserving every full-reach result. At 62.5% it passed 8/12
combinations and 1,397/1,536 fresh reads. At 50% it passed no combination
and got 70/1,536 fresh reads. The prediction that the original models
would tolerate partial retraction held only for some addresses.

[Full-reach results and weights](../../ribbon/tree/results/router_school_20261211.json) ·
[Mixed-reach results and weights](../../ribbon/tree/results/router_mixed_reach_20261211.json)
