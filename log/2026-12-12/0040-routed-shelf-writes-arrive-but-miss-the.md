## 2026-12-12 00:40 — Routed shelf writes arrive but miss the reference read

[Prediction](0035-prediction-for-the-routed-shelf-ring-write.md) · [Per-trial scores](../../ribbon/tree/results/routed_ring_20261212/trials.jsonl.gz) · [Counts by density](../../ribbon/tree/results/routed_ring_20261212/summary.json) · [Interactive replay](../../docs/volume/router.html#routed-ring)

The address-bound adapter delivered every intended command and issued zero unauthorized commands in 2,880 trials across all four densities. The same command histories passed all exact-latch read checks. The shelf bit missed the first sign change in every write-bearing trial at the reference deadline. A direct two-tick field write reproduced that failure, isolating the ring's response time from routing and arbitration.

At supported 1×–3× ring density, each fixture below has 432 trials (three frozen router checkpoints × three fresh placements × three densities × eight directed pairs × both polarities). Ring scores require both signed outputs, with every scheduled read passing within a trial.

| Fixture | Bound delivery and exact deadline | Ring at reference deadline, two ticks | Ring at shelf offset, two ticks | Ring after last 60 quiet ticks, two ticks |
|---|---:|---:|---:|---:|
| Stale route | 432/432 | 0/432 | 432/432 | 432/432 |
| Payload first | 432/432 | 0/432 | 432/432 | 432/432 |
| Address first | 432/432 | 0/432 | 432/432 | 432/432 |
| Withdrawal | 432/432 | 432/432 | 432/432 | 432/432 |
| Equal repeat and opposite overwrite | 432/432 | 0/432 | 432/432 | 432/432 |

Across the supported band, the bound arm issued 2,592 legal commands, including 432 equal repeats and 432 opposite overwrites. Both the exact latch and the ring kept the rival's original sign throughout all bound trials. In the 432 withdrawal trials the target was still the sole active leaf at tick 6 and the tree was dark by tick 9. There were zero bound commands on withdrawal.

### What the controls changed

- The lone stale rival appeared at tick 0 in 180/432 switch trials at supported densities, fewer than predicted. The unbound one-hot adapter wrote to the rival in all 180 of those trials and in zero of the remaining 252. All 180 rival rings subsequently held the wrong sign with the two-tick drive. The bound adapter wrote the target in all 432. The held-out ½× geometry had 60 additional confirmed lone-rival cases, with the same delivery split.
- With the route settled, removing the marker check yielded 432 early target writes in the payload-first fixture. The exact latch still showed the intended sign at the deadline in all 432. Removing the payload check consumed the old sign in 432 address-first trials and authorized 432 premature writes before cancellation in the withdrawal fixture. Those withdrawal writes repeated the held sign, so neither receiver's deadline state detected them. The command trace detects both forms of premature access.
- The one-tick ±0.5 drive scored 0/1,728 on complete write-bearing trials even at the shelf read offset. Two ticks scored 1,728/1,728 there, but 0/1,728 at the reference read. The direct two-tick control matched both counts. In the 1× replay the equal repeat read was already positive at tick 21. At tick 37 after the negative overwrite the ring was still positive, about +0.64, while the exact latch was negative. The short deadline exposes the sign-change lag even though the two-tick drive eventually takes.
- At diagnostic ½×, the bound two-tick arm passed the later reads in just 192/576 write-bearing trials and the final hold in 240/576. The old shelf result already excludes ½×, reports weak one-tick rejection and difficulty with low-amplitude two-tick writes on the longest rings. The ready part rests on one lineage. These runs cover a three-slice ring, ±0.5 drives, quiet retention, two sinks on opposite branches and deterministic timing skews. They do not extend the earlier 8-leaf reference's co-located competition check or the directional router's reported 128-leaf low-density rival failures.

### Provenance and reproduction

The files recovered from local `6fbfbddb2ebd8ee5500c07d10888cfbfc890706a` (worktree `bbfe`) are `ribbon/tree/router_field.py`, `ribbon/tree/routed_latch_probe.py`, and the three files `volumes/engine.py`, `volumes/artifact.py`, `volumes/__main__.py`. The reference wrapper now accepts a width argument with its original eight-leaf default. Its exact `memory` module in `volumes/examples/latch.json` is reused verbatim. The unchanged mixed-reach checkpoint data and filtered phase reader were already tracked. The frozen shelf checkpoint dates to `a07e86e1c5c235084948a93c0e2edd90c8b007ac`. See the [shelf measurement](../2026-12-09/0957-bit-school-round-4-one-part-flicker-proof-and.md) for the measured minimum write duration and shelf bar.

Python 3.13.5, PyTorch 2.6.0 CPU with one thread and NumPy 2.5.4. The first launch stopped before generating trial rows because the reference's imported sphere code set Torch's default to double. The shelf imports now precede that side effect and the combined replay runs in float32. The independent eight-sink reference reproduction reported the original per-fixture counts and verified 40 exact artifact cases. The engine suite passed 12 tests.

A second run reproduced the compressed 14,400 trial records, summary and replay byte for byte. Node 22.17.1 exercised the replay controls and checked 4,900 displayed ticks across both sinks against the generated Python data, including the deadline jumps.

```powershell
python -B ribbon/tree/routed_ring_probe.py routed_ring_out --replay routed_ring_replay.js
python -B -S volumes/check_engine.py
```

### Shelf decision

The held-out deadline bar failed. The evidence supports two-tick signed storage at the shelf settling interval with the explicit adapter, and it leaves the exact receiver as the verified reference for immediate reads. The analytic orientation, current-address label and match, pooled one-hot arbitration, independently scheduled marker and payload-valid strobe, request/cancel state, payload hold, once-per-request interlock and pulse shaping are all still scaffolded. Reuse at the current deadline needs a shelf read that changes sign on time under direct drive, and a field port that rejects a lone stale receiver and unpaired arrivals without the harness cues. The two-sink comparison stops here.
