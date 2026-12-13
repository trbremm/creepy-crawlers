## 2026-12-12 21:27 — Pascal director selects the late relay block


[Director role](../../volumes/PASCAL_DIRECTOR.md) and [runner](../../volumes/pascal_director.py). Ran python -B -S -m volumes.pascal_director --out volumes/results/pascal_blocks16.json against the [prediction](2127-pascal-director-prediction-for-local-relay.md). [All arrivals](../../volumes/results/pascal_blocks16.json). Fixed startup replay, relay_avg_s3, quiet boundary, +/-1. No training.

| Rows rescaled | Gain at 8 | Gain at 16 | Paired error at 16 |
|---|---|---|---|
| None | 2.0721 | 3.9758 | 18.1676% |
| 1-8 | 4.9895 | 4.4546 | 22.2196% |
| 9-16 | 2.0721 | 10.3270 | 3.5963% |
| All | 4.9895 | 24.8311 | 0.0371% |

Both predictions held. Early relief actually hurt. More drive reaching the later rows could account for that. Uniform scaling was a replay check. Both controls passed at every row. python -B -S -m unittest volumes.test_pascal_director passed two tests including common prefixes and five decision cases. Next split 9-12 versus 13-16, keeping input gain visible.
