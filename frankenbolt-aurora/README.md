# Aurora

A Frankenbolt with two memories of place. Lumen's map accumulates evidence
about light, vertical motion and resistance. Aurora adds a fading trace of
recent visits. She can keep what she learned somewhere while losing the
short-lived reluctance to return.

## Give her a life

Use a fresh folder on this branch. Add `--lumen` for two independent boxes.
Omit `--terrain` to try a level floor. Keep the same options and folder to
continue a life. The local checkpoint stays out of Git.

~~~powershell
python -m pandora.dreamscape spawn/local/aurora --aurora --terrain --rounds 2
python -m pandora.check_dreamscape spawn/local/aurora 2
~~~

Read Dreamscape.md there. For a closer look try this after a room. It prints
estimated grid addresses and the strength still available at the last tick.

~~~python
import json
from pathlib import Path
run = json.loads(Path("spawn/local/aurora/latest.json").read_bytes())
trail = run["states"]["aurora"]["memory"]["trail"]
for site in trail["sites"].values():
    age = trail["ticks"] - site["tick"]
    print(site["x"], site["y"], round(site["value"] * .978 ** age, 3))
~~~

## Inside the brain

[Mendel](../mendel/aurora.py) validates a frozen extension of Lumen Release.
It inherits that brain's adaptive forecast, map alignment, effort response,
communication pathways, episode replay and directional resistance. No model
chooses an action. [The new tissue](../volumes/aurora.mjs) uses estimated
displacement from the existing map. The experiment supplies the geometry,
decay and coupling. Experience supplies the stored activity.

Each visit fills 35% of the remaining capacity of one site. Its strength
halves in about 31 ticks at 10 Hz. At most 41 by 41 sites fit. Signed
addresses prevent a wrapped slot from impersonating another place.
Twelve directional cells sample neighbouring sites and exchange activity
with their neighbours. Their inhibition changes heading. The inherited
speed, brake and motor ceiling remain in place. The trail survives rest
without rehearsal. This is a fixed developmental mechanism with changing
state. It does not learn its own decay constant.

## What happened

Each entry gives **distinct 16 mm cells / powered stall ticks**, summed
across runs. A stall means under 0.4 mm of travel in one powered tick.
Coverage is an exploration measure. It cannot establish an internal desire.

| Dusk starts | Aurora | Lumen | Lumen Release |
|---|---:|---:|---:|
| After still room, level (3) | 41 / 39 | 38 / 37 | 52 / 25 |
| After still room, relief (3) | 19 / 42 | 14 / 84 | 13 / 53 |
| Fresh, level (6) | 121 / 14 | 111 / 25 | 115 / 22 |
| Fresh, relief (6) | 70 / 41 | 62 / 42 | 69 / 36 |

Each powered brain left 10 of 12 level corners within six seconds. The
passive ball left none. On relief all four arms left the same six corners.
The new trail changed 1,051 of 1,080 rounded commands in matched replay.
The fresh relief advantage over Release was one cell with five more stalls.
Keep both parents. See the [notebook](../log/2026-12-18/0742-aurora.md)
for the failed predictions and the next comparison.

## Reproduce

~~~powershell
python -m pandora grow "We covered a lot of ground, time to make a new brain with all the power of the engine now" --body Frankenbolt --test aurora --out spawn/local/aurora-audit
python -m pandora verify frankenbolt-aurora
python -m pandora.aurora_fresh
python -m unittest pandora.test_aurora pandora.test_lumen_release pandora.test_dreamscape
node --test pandora/test_dreamscape_health.mjs
~~~

The first audit includes room transitions, matched sensory playback,
motor-off drift and four independently reset corner poses per seed.
The second study starts directly in dusk and verifies fresh.json.
No peers, hardware, real-world transfer or wholesale replacement claim.
