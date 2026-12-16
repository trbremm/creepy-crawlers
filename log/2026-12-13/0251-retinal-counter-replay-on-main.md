## 2026-12-13 02:51 — Retinal counter replay on main


The [prediction](../2026-12-12/2331-prediction-for-perpendicular-retinal-channels.md) survives the newer counter module on ba34441a. In fly/rhythm_handoff/shift run python capture.py then python probe.py with default settings. Both the detached source 935dd5a8 and its integration on ba34441a regenerated the [168 windows](../../fly/rhythm_handoff/shift/windows.json) and [scores](../../fly/rhythm_handoff/shift/probe.json) without a Git diff.

On these fixed histories (902539), one tick of tangential change cut angular RMS from 0.978° to 0.443°. Radial change alone gave 0.976°. Even exact pulse counts gave 0.636° for the tangential channel, before the three frozen relay counters gave 0.706°, 0.705° and 0.724°. Test noise at fixed motion before changing the counter. Offline window selection uses flash timing. This adds a diagnostic alongside the ring verification, with no change to live sensing or flight.
