## 2026-12-11 10:55 — Zeta placements tie shuffled sockets and crowded crossings need angular space

Ran the two predictions on the first three arcs and on ten critical-line
returns. Both scripts use Python with PyTorch, NumPy and mpmath.

```sh
python ribbon/zeta_layout.py docs/volume/results/zeta_layout_20261211.json
python ribbon/zeta_crossing.py docs/volume/results/zeta_crossing_20261211.json
```

The loop test used three frozen travel/hold seed pairs, two open arms and
24 patterns per seed and arc. The arc lengths 7.72, 4.23 and 9.95 gave rings
of 24, 8 and 24 slices after rounding to multiples of eight. Each pair of
close-approach taps had six matched shifts on the same ring.

| Arc | Radial tap RMS | 25° tap RMS | Radial 320-tick tip | 25° tip | Median shifted 25° tip |
|---|---:|---:|---:|---:|---:|
| 1 | .242 | .000 | .720 | .821 | .810 |
| 2 | .226 | .000 | .718 | .807 | .789 |
| 3 | .243 | .000 | .748 | .802 | .791 |

Tap RMS compares the socket read with the intended slice. The tip score is
one minus squared error divided by target power. All 42 directional sockets
(two at each of seven placements on each of three arcs) admitted exactly the
intended slice. The small differences in tip score across placements
also occur with ideal reads. The other branch's exact anchor was outside
the radial port's reach in all 42 sockets. The radial errors came from
other slices it could hear. The placement hypothesis missed its leakage
criterion on all three arcs.

The one-lap scores for travel seeds 1, 2 and 3 were .646–.658, −.002 to
effectively zero, and .883–.902 across arcs. Seed 2's arm recall measures
retention of a controlled write from a nearly flat ring read, so its good
tip score does not establish a working loop-to-memory path.

In the crossing follow-up, two or three deliberately competing sources share
one point. Each geometry and cone width used eight groups of consecutive
returns, three jitter seeds and 16 draws per group and seed. A tap counted
as isolated when its intended source supplied at least 95% of the weight.

| Geometry and cone | Two senders | Three senders |
|---|---:|---:|
| Zeta angles, radial | 0/768 | 0/1,152 |
| Zeta angles, 15° | 640/768 | 652/1,152 |
| Zeta angles, 25° | 594/768 | 453/1,152 |
| Zeta angles, 40° | 468/768 | 294/1,152 |
| Evenly spaced, 25° | 768/768 | 1,152/1,152 |

At 15°, 27 two-sender and 23 three-sender zeta taps went silent under
jitter. At 25° all taps received a signal, with cross-talk at the failed
taps. The even-angle control used the same port rule and perturbation
protocol. This second check was geometric, with no recurrent volumes.

The next geometry worth testing for a combined part would retain the
arc-length proposals and give the junction's sockets independent headings.
The first trial used a read-only tap, an explicit encoder and a whole-arm
write. A root-only write with the ring running is the remaining integration
test.

[Loop and hold data](../../docs/volume/results/zeta_layout_20261211.json) ·
[Crossing data](../../docs/volume/results/zeta_crossing_20261211.json) ·
[Replay](../../docs/volume/zeta.html)
