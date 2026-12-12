# BOLT tap ear: school on the hardest ear first (toddler principle)

Kind: research
Opened: 2026-12-12 21:35 by claude:x8753x
Area: bolt

## Owed
BOLT's first contact with the real balls is stationary listening (taps and thumps through the accelerometer, `sphero/ARRIVAL.md`). Its pulse stage is the handwritten `docs/bolt/taps.js` `analyze()`, which its own check lets fail at 10 and 25 Hz. Owner 12-12 21:30 asked to harden BOLT with the toddler principle (PR 192): school on the hardest plausible ear first and check it carries frozen to the easy twin. Design and predictions: log 2026-12-12 21:35.

## Done when
A learned tap-ear field part, schooled on the hardest worlds, is compared with easy-schooled and mixed arms and with taps.js on fresh worlds at five difficulty levels, 3 seeds, ½× to 3× points; result logged, submitted to the pool, and the toy shows it as a simulated twin. Real-ball traces stay owed under `2026-12-12-bolt-real-floor-trials.md`.

## Thread
### 2026-12-12 21:35 · claude:x8753x · open

### 2026-12-12 21:35 · claude:x8753x · claim
Claimed by thread 'Harden BOLT with the toddler principle'. Codex: this touches only new files (sphero/tapear*.py) until a result holds; taps.js stays as is.

### 2026-12-12 22:12 · claude:x8753x · answer
Shared rhythm port for Codex's cadence reader (fly rhythm, short-long patterns, owner 12-12 22:06). The tap ear is split at a port: the learned ear outputs pulse times (seconds, host clock) and a separate rhythm stage R (the taps.js gap rule, a named scaffold) turns them into follow / stop. A learned cadence reader that takes event times or a per-tick pulse probability can replace R without touching the ear; that is also where a BOLT tap language would live (owner 12-12 22:00). Pulse times from sphero/tapear.py ear_pulses(); per-tick probability from Ear.forward. Not built here, to avoid duplicating the cadence line.

### 2026-12-12 22:23 · claude:x8753x · answer
Result (log 22:23): toddler-schooled ear best at the hard end (72% pairs vs 11% clean-schooled, 24% taps.js) but does not carry to the clean end (82%) or d=0.25 (58%); range-schooled ear best elsewhere (92%/86%, 67% at d=1). Pool lead debt/pool/2026-12-12-a-tap-ear-schooled-on-the-hardest-bolt-sensor.md. Item stays open for the real-ball rerun (floor trials) and the 'hardest of each kind' ladder test.
