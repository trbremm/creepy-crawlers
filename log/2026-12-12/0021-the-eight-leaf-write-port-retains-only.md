## 2026-12-12 00:21 — The eight-leaf write port retains only confirmed commands

[Prediction](0018-prediction-for-the-eight-leaf-write-port.md) · [Raw numeric traces](../../ribbon/tree/results/routed_latch_20261212/traces.jsonl.gz) · [Exact artifact](../../ribbon/tree/results/routed_latch_20261212/artifact.json.gz) · [Router replay](../../docs/volume/router.html#routed-write)

Ran a fixed-input field replay at eight leaves with all eight addresses, frozen checkpoints 1–3, placements 6121–6123, and ½×/1×/2×/3× density. Python 3.13.5, PyTorch 2.6.0 CPU with one thread, NumPy 2.5.4. No training or threshold changes. Ran 288 matched trials per arm per fixture, with 22 ticks and eight retained bits per trial.

| Fixture | Unpaired + payload-valid | Paired marker | Ungated |
|---|---|---|---|
| Early address only | 288/288, no write | 288/288, no write | 0/288, stale set at 3 |
| Late payload | 288/288, set at 6 | 288/288, set at 6 | 0/288, stale set at 3 |
| Withdrawal before payload | 288/288, no write | 288/288, no write | 0/288, stale set at 3 |
| Same value repeated, then clear | 288/288, commands at 6/12/17 | 288/288, commands at 6/12/17 | 0/288, commands at 3/9/15 and bit left set |
| Co-located competing receiver | 288/288, no write | 288/288, no write | 288/288, no write |

Both confirmed arms first retained true at tick 7 in the late and repeat fixtures. The repeat issued a separate set at 12 while the bit was already true and cleared the bit at 18. During withdrawal the intended leaf was still active at tick 6 when the delayed payload arrived. In the late case at that tick, the weakest intended receiver was 0.968239 and the strongest other leaf was 0.022009. The competition duplicates the target sample coordinates as a read-only receiver. It tests the veto when both receivers light. A lone wrong receiver and independently skewed marker/payload were outside the fixtures.

The adapter records the unchanged receiver means, per-point leaf sigmoid outputs, bus amplitudes and paired marker lanes before decoding. It sends a one-tick set or clear flag per leaf to the compiler's existing latch module. The exact circuit delays both flags by one tick, keeps state locally, and exposes the signed accepted command and held flag. Expectations come from the predeclared stimulus schedule and intended address. The 4,320 observed trials map to 72 distinct command histories and expectations. The verifier accepted the 40 passing cases and rejected the 32 distinct ungated histories against the same expectations. A deliberately corrupted held check also failed with the case, tick, port, expected value and observed value. The checked-in compressed artifact contains the passing histories.

### Provenance and comparison

- `3f830722d52f09c6a6ad475c765aa5a3d87b77e8` supplied only `ribbon/tree/router_field.py`. Its result log reported 288/288 fresh and withdrawn routes per directional arm at eight leaves, with three failed rival checks at 128 leaves on the same low-density geometry. This probe uses its already tracked frozen mixed-reach checkpoints, placement generator and 25° masks.
- `6684c9f1d08db97696af594ff421cf593f2ca59c` supplied only `volumes/engine.py`, `volumes/artifact.py` and `volumes/__main__.py`. The `memory` module in `volumes/examples/latch.json` was already tracked and is reused verbatim.
- `f4fd87c2c8386e043280b4df53ee36b3e2c05bd4` supplied the baseline protocol and archived results. Its paired arm routed 486/486 valid requests with zero writes on 54 withdrawals. The learned tape still had 592 incorrect post-request symbol-cell comparisons in seed 2, despite correct command delivery. The earlier unguarded and split-marker arms each wrote on all 54 withdrawals. This trial reuses the already tracked phase reader, 0.25 marker amplitude, 0.75 update coefficient and eight lanes in a matched layout. The common request-live and once-per-request checks and paired marker launched with payload are adapter inputs. The exact latch uses a one-tick write and needs no transport flush or stretched write in this replay.

### Reproduce

From the checkout root, use fresh output paths.

```powershell
python -B ribbon/tree/routed_latch_probe.py routed_latch_out --replay routed_latch_replay.js
python -B -S -m volumes build routed_latch_out/descriptor.json --out routed_latch_out/artifact.json
python -B -S -m volumes verify routed_latch_out/artifact.json
python -B -S volumes/check_engine.py
```

The CLI verified 40 cases and the engine suite passed 12 tests. A second run reproduced the raw JSON records, descriptor and site replay byte for byte. The browser replay controls were checked against the generated Python data at all 110 fixture ticks in Node 22.17.1.

### Shelf decision

Keep this as an exact reference for the next field-port test. Before advancing to a real shelf memory, show local confirmation under independent timing skew, reject a stale or lone wrong route across a live address change, and verify delivery and retention separately on the actual memory at its input duration and density ranges. That evidence is needed to remove the harness request clock, payload strobe or marker launch, interlock and pooled one-hot veto. The analytic orientation scaffold has its own retirement bar. An intrinsic directional response must reproduce the isolation and timing on fresh jitter, including low-density boundary cases.
