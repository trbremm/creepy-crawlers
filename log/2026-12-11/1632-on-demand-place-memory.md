## On-demand place memory

Prediction before running. A prediction circuit asks for the measured response of a place when a rolling ball is about to cross into it. An observer writes what happened only after the stroke. The memory has a recent three-visit register and an accumulated register. Reads only return facts. Compare no query, the requested place, a swapped address, and reading only the accumulated register. The body and motor sequence stay matched across arms, so the first measurement is the value of the recalled observation. Expect repeat-visit error to drop, unknown places to use the open-floor prediction, and a changed place to produce stale predictions until new evidence replaces older observations. Test three floor layouts and keep each trial.

The [interactive probe](../../docs/bolt/place-memory.html) uses the existing rolling shell and a fixed stroke. Each place record stores how far that stroke moved over 0.32 s. The predictor uses the expected crossing to request a place key and decides whether to use the recent or accumulated response. Memory is an exact register reference here, with no volumes trained. It never issues a request or sends an actuator command.

Ran 324 deterministic strokes, 27 per floor layout and policy across three layouts with independent bounded measurement-noise seeds. All four policies produced identical motion and identical writes on every matched stroke.

| Forecast source | Repeat visit mean error (12) | Unfamiliar place mean error (6) | First visit after change (3) | Fourth visit after change (3) |
|---|---:|---:|---:|---:|
| No read | 9.82 mm | 9.82 mm | 13.09 mm | 13.09 mm |
| Correct key, recent | 0.45 mm | 9.82 mm | 19.57 mm | 0.45 mm |
| Correct key, all visits | 0.37 mm | 9.82 mm | 19.58 mm | 12.25 mm |
| Swapped key, recent | 19.59 mm | 9.82 mm | 0.46 mm | 0.46 mm |

The swapped key deliberately points to a neighbouring patch of opposite grip in the original map. After the test changes only the visited patch to the opposite grip, that neighbour happens to match it, explaining the misleadingly good changed-place result. Unfamiliar reads return an empty result and keep the open-floor forecast. A recent fact can still be wrong immediately after the world changes. Closed-loop use, map formation without known addresses, and a shelf implementation of the registers are outside this first reference.

Reproduce with `node volumes/on-demand-place-memory.cjs /tmp/on-demand-place-memory.json`. [Raw trials](../../volumes/results/on-demand-place-memory-2026-12-11.json.gz).
