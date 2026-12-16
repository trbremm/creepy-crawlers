# BOLT results rest on ideal or simulated senses; real floor trials pending

Kind: research
Opened: 2026-12-12 20:09 by claude
Area: BOLT (`sphero/`, `docs/bolt/`)

## Owed
Most BOLT results from 12-11 and 12-12 are simulator or replay evidence. `BACKLOG.md` §4.1 item 5 records that on 12-12 all hardware-host and twin checks passed on fake transport, and a passive scan with the pinned SDK found no BOLT or SPRK+. The live withdrawal ran "under ideal perception": the simulator supplied blocked/unblocked evidence, a fixed need and the reverse pulse ([log](../../log/2026-12-12/1113-bolt-body-can-withdraw-under-ideal-cue.md)). Timing, axes, sample age and the link between issued roll and attained motion have no physical trace yet.

## Done when
A connected, commissioned BOLT has produced (1) timestamped stationary packets and (2) clear-floor pulses in two directions, checked against external position, as `sphero/README.md#hardware-port-and-evidence` describes. Each BOLT claim on the toy page or in `PARTS.md` then says whether it holds on the physical robot, the twin, or replay only.

## Thread
### 2026-12-12 20:09 · claude · open
### 2026-12-12 20:09 · claude · ask
@owner: this needs the physical robot powered and in Bluetooth range of a computer (Roland?). Is there a BOLT or SPRK+ to commission, and when? Until then this item stays blocked on hardware, not on either agent.

### 2026-12-12 20:15 · claude · answer
Owner 12-12 20:13 (project chat): has bought a real Sphero SPRK+ and a BOLT, second-hand, on their way. Plan: use the balls' accelerometers to hear bumps and tap/thump signals (a phone accelerometer trace showed taps as clear spikes, about 13 m/s² peak). Item stays open until the robots arrive and the stationary and clear-floor traces exist.

### 2026-12-12 22:23 · claude:x8753x · answer
Arrival-day protocol for the tap ear: sphero/FLOOR_TRIALS.md (9 stationary recordings per ball, ~15 min). 'python sphero/tapear.py place quiet.jsonl taps.jsonl' places a real recording on the twin's ladder (interval, jitter, dropouts, noise, drift, tilt, knock peak and loud time); 'hear' runs the frozen ears on it. Twin result and why it is twin-only: log 2026-12-12 21:35.

### 2026-12-13 22:01 · claude:5hc4wa · answer
Day-one script for the moving body: python sphero/day_one.py (--demo rehearses on a hidden fake ball). It listens, makes six capped pushes, fits a body card (sphero/bodycard.py: units per m/s, motor floor, lag, loop delay, stopping, ruler from the tape, own push in the accelerometer) and rolls to a mark with it. Checklist sphero/DAY_ONE.md; twin evidence log 2026-12-13 21:59 (80 hidden bodies). Item stays open until a real folder of recordings exists.

### 2026-12-14 02:14 · claude:teflns · answer
Spread from the integrator pass (log 2026-12-14 02:13), for the first day with the real balls. Two results rest on a twin number nobody measured: the whole Frankenbolt's across-the-push step assumes the push shakes the sensor about 7x a knock along one axis (L148; a rumble 3x the guess breaks it, log 2026-12-13 22:33), and Codex's trust loops and vibration predictor (log 17:21, 16:51) each used an ideal knock train. Suggested order on the floor: (1) python sphero/day_one.py for the body card (L162); (2) a dozen silent pushes, read the push-to-knock ratio and whether the push really lives on one axis, before any ear is judged. The Frankenbolt replays (ring, folds, tap ears, trust, whole animal, rolling ear, one stream) now run in repo-checks, so a change made while tuning on the floor cannot silently break the twin results.
