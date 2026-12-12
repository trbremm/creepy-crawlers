## 2026-12-11 15:17 — Fly compiler routed tape and regrasp results

Protocol: [pre-run entry](1510-pre-run-fly-compiler-tape-routing-and-tentacle.md). Ran the experiments in a separate snapshot with Node 24.24, Python 3.12, PyTorch 2.15 CPU, and MuJoCo 4.1.

## Fly

`python -B fly/compile_field_live_probe.py results/fly-compiled` (create the empty output directory first), then `node fly/compiled_flight_live_probe.mjs results/fly-compiled results/fly_compiled_20s.json 20`. Both output paths are exclusive. The probe adds floating-point tanh only to the experimental lowering. The six held trace configurations (three seeds, 1× and 2×, 60 ticks each) matched shelf JS exactly. Maximum difference from stored Python was 2.144e−5. Full and cut 1× scheduled adders both matched all six 20-second baseline trajectories (three seeds, worlds 751 and 787, 40,000 physics ticks per trajectory). Every arm collected 71 fruit, landed softly 41 times and had zero crashes across the six trajectories. Pruning removes 32 scalar operations per cut adder at 1× and 64 at 2×, without removing recurrent state needed by x. This measures trace equivalence, not runtime speed. The two shorter arms also matched in all six 4-second cases. The engine's ten existing tests passed.

[20-second replay data](../../results/fly_compiled_20s.json) · [4-second replay data](../../results/fly_compiled.json) · [schedule counts](../../results/fly-compiled/sizes.json)

## Routed tape

`../github-checkout/.venv/Scripts/python.exe -B tm/routed_write_probe.py results/routed_tape.json`. Used three router/tape seed pairs, three layouts per pair, eight leaves, and 60 requests per layout and mode. The receiver writes to the only active leaf after confirming a paired phase change. The harness explicitly flushes the transport after withdrawal and stretches the confirmed write to the shelf tape's trained write duration. It has no moving head.

Paired routing got 486/486 valid requests to the right cell with the right value and no early writes, and issued zero writes on 54 withdrawals. The stored tape matched every post-request cell check for seeds 1 and 3. Seed 2 produced 592 mismatches across 1,440 post-request cell checks even though its write inputs were correct. Split and unguarded each delivered only 9 valid writes with correct address, payload and timing, issued 531 premature writes, and wrote on every withdrawal. This configuration deliberately lets the split marker arrive at tick zero, before the payload at tick 3–5. It does not characterize smaller skew. [Raw requests and tape readouts](../../results/routed_tape.json.gz).

All 231 valid requests that repeated the immediately preceding valid payload arrived correctly in the paired arm. Neither control committed any of those repeats with the correct address, payload and timing. Neither control could defer its single write after an early confirmation.

## Tentacle

`../github-checkout/.venv/Scripts/python.exe -B walk/regrasp_probe.py results/wrap_regrasp.json` with `MUJOCO_GL=disable REACH=pose BEND=wrap T_DROP=5 T_END=7 TP=1`. Reproduced stock 64/108, rolling 67/108 and held 65/108; held plus regrasp reached 67/108. Both recovered worlds were in the same 12-segment seed. Regrasp issued 49 new requests. Rolling recorded 30 automatic curl restarts. The counters have different units, requests per controller and restarts per joint. No arm launched an object. [Per-world wrap data](../../results/wrap_regrasp.json.gz).

`node walk/tentacle_toy/multi/capsule_regrasp_probe.mjs '' compare-regrasp` ran nine 24-second episodes in the deformable feeding fixture, with the same eight prey and disturbances across arms per seed. Capsule volume error stayed below 1e−12 in all nine episodes. The scope was the existing three deterministic world seeds and one frozen controller.

| Stroke policy | Deliveries by seed (11, 29, 47) | Catches | Slips | Held completions | Regrasp requests |
|---|---|---:|---:|---:|---:|
| Stock | 6 / 5 / 5 | 25 | 4 | — | — |
| Held | 4 / 5 / 3 | 28 | 5 | 26 | 0 |
| Held plus regrasp | 4 / 4 / 8 | 29 | 5 | 32 | 10 |

Stock reproduced the prior deliveries at all three seeds. Regrasp improved deliveries relative to held alone in only one world, with an aggregate 16 versus 12. It tied stock at 16, with two lower counts and one higher count. Keep the existing live feeding controller as the baseline. This transfer held the bend cell's muscle commands after confirmation. The wrap fixture instead held joint targets with gravity compensation, so the two experiments test the same event logic with different actuator control.

[Raw spatial feeding results](../../walk/results/tentacle_spatial_20261211T142021760Z_11-29-47.json.gz).
