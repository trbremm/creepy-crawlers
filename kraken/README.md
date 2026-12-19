# The kraken

[Play the tidal garden](../docs/kraken/garden.html) · [Portable HTML](results/garden-v1/Tidal-Garden.html) · [Tour](results/garden-v1/garden.mp4) · [Build and controls](../log/2026-12-19/1228-kraken-habitat.md)

[Childhood film](results/childhood-v1/childhood.mp4) - [Fork a saved childhood, grow siblings or reunite a separately trained head and arms](../log/2026-12-19/1153-kraken-childhood.md)

[Eight arms, one swim](results/ring-v1/octopus.mp4) - [Two routes for a missing touch](../log/2026-12-19/0912-kraken-ring.md)

[Same approach, different contact duration](results/wave-v1/contact.mp4) - [Matched pressure forks and short windows](../log/2026-12-19/0501-kraken-pressure-contact.md)

[One returning pulse changes a later reach](results/wave-v1/pulse.mp4) - [Timing controls and failed postures](../log/2026-12-19/0321-kraken-pressure-wave.md)

[One changed lesson, two reaches](results/grove-v1/bridge.mp4) - [Map](results/grove-v1/map.png) - [Pressure memory experiment, controls and failed postures](../log/2026-12-19/0124-kraken-pressure-grove.md)

[Can pressure alone carry a learned choice?](../log/2026-12-19/0112-kraken-pressure-only.md) An isolated experiment with fixed connections, delayed outcomes and memory transplants.

**Swimmer B on film** · [Free swim](results/pressure-v2/swim.mp4) · [Feeding](results/pressure-v2/feed.mp4) · [Pressure replay at 20x slower speed](results/pressure-v2/wave.mp4)

The first two videos show separate v13 simulations from the same start. The moving grid tracks camera translation. The last shows the measured connected minus omitted response to one taste error with log brightness. To regenerate, copy results/pressure-v2/genome.json into a scratch directory NEW. From the repository root run `node kraken/routes.mjs NEW pressureFilm 1` then `python kraken/pressure_film.py NEW` with Pillow, imageio-ffmpeg and Windows Segoe UI. This reuses the forage film rendering method, checks the first four seconds of free-swim path and matches the archived feeding timeline.

[Internal pressure and eight communicating lobes](../log/2026-12-19/0051-kraken-pressure.md) · [Watch a missing taste travel across the ring](results/pressure-v1/wave.png)

Run the pressure swimmer offline from the repository root with `python -m pandora.kraken_pressure NEW 13` in a fresh directory. Version 12 uses pressure stimulation alone. Version 13 also moderates recurrent input. Both start from the three archived omission swimmers, refill energy once and run free swimming and feeding comparisons. The browser toy retains its previous default.

[What happens when a meal never arrives?](../log/2026-12-18/2332-kraken-omission.md) Compare learned timing with the same swimmer reaching through untouchable food.

[Can he change his mind before he runs out of energy?](../log/2026-12-18/2316-kraken-abandon.md) Follow the light gates, grips and reserve through a food reversal.

**[Latest evidence across eight Kraken branches](../log/2026-12-18/2310-kraken-consolidation.md)** includes the arm-only swim, timing controls, feeding trials and replay checks.

## Original jet swimmer

[Toy](../docs/kraken/index.html) · [Predictions](../log/2026-12-16/2217-prediction-the-kraken-eight-arms-and-a-jet-in.md) · [Results](../log/2026-12-16/2235-the-kraken-through-pandora-its-own-balance.md) · [Pandora route](../pandora/kraken.py) · [Mendel reader](../mendel/kraken.py)

Owner, 2026-12-16: "let's try approaching the tentacle again with the state of the art of the project? let's call it the kraken. It will have a full body and 8 tentacles and live in simple water simulation" and "you better be using pandora, I want to stress test and improve it as we go".

A mantle that jets through a steerable funnel, eight sucker arms of eight pieces round a mouth, eyes, a balance organ (statocyst), in the drag water of `water/web/water.js` plus mass. It hunts shrimp that dart away from anything that comes near.

## Run it through Pandora

~~~powershell
python -m pandora grow "let's call it the kraken. It will have a full body and 8 tentacles and live in simple water simulation." --out spawn/local/kraken-1
python -m pandora verify spawn/local/kraken-1
~~~

Pandora keeps the words, writes the wants sheet from the [body card](../autobrain/bodies/kraken.body.json), labels every supplier, has Mendel read and regrow the [genome](genome.json), runs the creature in a separate Node process with no hive module, judges it against the test fixed in the prediction entry, asks the hive (bounded) which open line to test next and files the open lines in Needs. About 3.5 minutes on 4 cores.

## Files

| File | What it does |
|---|---|
| `../autobrain/bodies/kraken.body.json` | the body card; the funnel's sign is left out on purpose (`cannot_say`) |
| `kraken.shape.json`, `genome.json` | geometry the card does not hold; what the kraken is born with |
| `grown/clock16/` | the mantle's rhythm: `python -m volumes grow "Flash every 16 ticks"` |
| `../docs/kraken/kraken.js` | grow, water with momentum and a jet, the brain, the lagoon (browser and Node) |
| `lab.cjs`, `experiment.cjs`, `run.sh` | the shelf runtime in Node and the first test (11 arms x 3 eye seeds x 10 worlds) -> `results/first.json` |
| `build_page.py` | writes `docs/kraken/genome.js` for the toy (`--check` in CI) |
| `../pandora/kraken.py`, `../pandora/test_kraken.py`, `../mendel/kraken.py` | the Pandora route, its fast tests, Mendel's reader |

## What it found (30 days per arm)

Its own balance organ reads the funnel's sign at birth: 30 of 30 on the plain and on the mirrored build, which then eat alike (2.17 and 2.13 shrimp a day); the plain sign typed into the mirrored body starves it (0.07). An elbow where two arm cords meet brings grips to the mouth (.83 eaten per grip) where a coiling arm does not (.48). Drag-only water flatters it (7.9 a day: no coasting through the open-fan refill). Approach is the weak link. Scaffolds: sucker reflex, elbow latch, the trial's arithmetic, the drive rule.

## Pressure studies, 19 December 2026

[Research map and the version 6 reader conflict](../log/2026-12-19/0843-kraken-crosscheck.md) · [How a touch between ticks reaches the brain](../log/2026-12-19/0818-kraken-pressure-touch.md) · [Cross-arm forecasts, physical controls and replay](../log/2026-12-19/0831-kraken-pressure-travel.md).

The experimental v21 pupil learned where to expect the next touch from synthetic stimulation of one arm. The [receiving arm](results/surf-v5/transfer.png) and the [motor comparison](results/surf-v5/action.png) tell different parts of the story. These are exploratory simulation results. The default swimmer is unchanged.
