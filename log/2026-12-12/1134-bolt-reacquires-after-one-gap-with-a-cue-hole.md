## 2026-12-12 — BOLT reacquires after one packet gap and loses some sustained cue coverage

The [pre-run stream test](1133-prediction-for-bolt-isolated-acceleration-gap.md) passed for a single missing sample. The matched cue test fell from six to four passing worlds. In 24 held-out histories the wrapper reproduced the no-drop stock port sample for sample. The unchanged missing-sample path resumed in 0/24 histories. A one-sample repair resumed on a genuinely measured, gyro- and encoder-aligned acquisition in 24/24 histories. It took 80–100 ms from the missing acquisition and 20–40 ms after the packet would have been delivered.

| History | No-drop passes | One-drop repair passes |
|---|---:|---:|
| Free roll | 6/6 | 4/6 |
| Brief shove | 6/6 | 4/6 |
| Sustained opposition | 6/6 | 4/6 |
| Release | 6/6 | 6/6 |
| All four in one world | 6/6 | 4/6 |

For seed 6733 on each floor, the gap landed at even acquisition tick 56. This tick is normally an encoder alignment anchor. Suppressing its estimated result opened an unknown tick at consumer tick 60. The first genuine usable update arrived on acquisition 58 at consumer tick 61. The rate window at acquisition 60 then lacked its 80 ms starting position at 56. The observer temporarily fell silent again, and the shortfall counter restarted from its empty persistence window when measurements resumed. Two late-query ticks were unknown and two showed a low cue. One of those low ticks was a fresh update and the other held it. Late sustained coverage dropped from 17/17 to 13/17 in both worlds. The free and brief traces each had two unknown approach ticks in these same worlds. A period of unknown evidence cannot establish quiet behavior.

The stock integrator consumed one estimated acceleration value only after both immediate real neighbours and the three gyro samples were available. Future measured aligned estimates inherit that interpolated past. The repair never filled a release-confirmation average with the estimated acceleration or called the estimated acquisition a fresh cue. In all 24 adjacent two-drop histories no interpolation occurred and there was no new cue at or beyond the gap. That arm marked evidence unknown 20–40 ms after the first missing packet would have been delivered. Eight histories held a high stale value for 208 unknown ticks in aggregate, exposing why an action consumer needs its own expiry or freshness policy.

This is fixed-input evidence at a 20 ms simulator cadence and the existing 40 ms encoder cadence. Packet matching preserved simulated plant motion and commands. The diagnostic archive records timing, aligned and measured acquisition identities, estimate provenance, cue strength, freshness and the observer's age/known status. The production integration and toys keep their existing behavior.

The remaining isolated comparison is between two histories at the displacement port. Both use provenance to withhold fresh evidence for the missing acquisition. One retains the explicitly estimated position as a possible window anchor, while the other discards that anchor as in this probe. Score the next genuinely measured 80 ms update, sustained-state persistence and bias after a gap at a sharp acceleration transient. Preserve the adjacent-drop unknown control. A later body experiment also needs a consumer that stays quiet on stale data and budgets time from the actual fresh cue.

Reproduce with `node sphero/check-bolt-motion-gap.mjs` from the repository root. Add an unused gzip output path for the full diagnostic. [Recorded replay](../../sphero/results/bolt-motion-gap-2026-12-12.json.gz).
