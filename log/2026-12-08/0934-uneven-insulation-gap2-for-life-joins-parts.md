## 2026-12-08 09:34 — Uneven insulation (gap2) for Life joins: parts learn poorly, joins still fail; Life composition line closed


**Run** (owner's PC, pushed 53b44a6 and 9ae1b3a): `ca/run_compose_gap2.sh` (`TS=16,24 ZV=2.4 GAPB=0.5 GAPT=1.35`, track training, shared curve): 9 schools, then 6 compositions, seeds 1–3, one run each. Lines in `ca/results/compose_runs.jsonl`. Design and predictions: LOG 2026-12-08 05:40 (in `log/2026-12-07.md`'s successor, the 12-08 entries of the old LOG.md).

**Schools** (% wrong at 16 / 24 / 32 settles; late input 2 / 4 / 8 settles):
- Life: 5.6 / 6.5 / 6.9 (late 5.8–6.0); 2.8 / 3.8 / 5.5 (late 2.6–4.1); 9.1 / 9.4 / 9.9 (late 9.0–9.2).
- fromcount: 1.18 / 1.28 / 1.44; 0.68 / 0.72 / 0.80; 2.38 / 2.56 / 2.80.
- count: 18.9, 12.4, 26.6 (failed, 3 of 3).

**Compositions** (% wrong at 24 settles, seeds 1 / 2 / 3; all dead ≈ 20.5 for T1):
- T1 hand-off 14.9 / 13.8 / 19.0; plain join 20.5 / 25.4 / 32.0; join + delay 24.9 / 23.8 / 30.4; delay + B hears only the port 14.4 / 16.4 / 28.5; membrane 20.5 / 21.4 / 22.5; glue 17.2 / 20.5 / 23.5.
- T2: counters failed, hand-off 22.3 in 3 of 3; every join at all dead or worse. Not informative.

**Predictions (05:40):** G2-1 (Life and fromcount ≤ 0.5% in ≥ 4 of 6): **failed, 0 of 6**. G2-2 (join within 1.5 points of hand-off): **failed, 0 of 3** (5.6–13 points worse).

**Reading.**
- Uneven clearance is much kinder than the even gap (Life 2.8–9.1% against 8.9–21.9%), and the parts do follow late input (late ≈ score). But they do not learn Life well: keeping points ≥ 1.35 from the output port leaves the port heard only at the curve's last band.
- Even with the interiors ≥ 1.85 apart, the plain join stays worse than hand-off. One coupling is left by construction: the port itself is shared, and it is only 0.5 from B's points, so B talks back into it. Distance alone cannot make a two-way link one-way.
- So on Life the route that works is the one in LOG 12-08 05:40: track parts with B hearing only A's port (within about 1 point of hand-off, 3 of 3). That is insulation by who listens to whom, not by distance.
- **Life composition line closed here** (owner 12-08: Life lacks the method's strongest suit; ca/ no longer a target). The composition work continues in the gait chain (`ribbon/gait.py`, LOG 12-08 07:20: sandwich training makes every pair join; long mixed bodies fade).
