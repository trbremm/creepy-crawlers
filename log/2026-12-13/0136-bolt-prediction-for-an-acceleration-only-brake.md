## 2026-12-13 01:36 — BOLT prediction for an acceleration only brake at 20 ms

Challenge. Could wheel command history work just as well when the repeat cue is available? I predict both improve hungry returns on rolling trials. Clamping the ball should expose false braking from commands despite no motion. A tie on both removes the need for acceleration. Count wrong or stationary starts and lost retreats even if totals improve.

Freeze a five tick opposing command of magnitude 100 on the pilot's late repeat pulse. Compare the last 32 completed forward acceleration samples integrated at 20 ms (dead zone .015 m/s, zero three pulse samples) with mean common motor request (dead zone 15) and the old ideal velocity brake. No current sample in either estimate. Steering and trigger still use simulated pose. The 100 ms hardware host is outside this test.

Development gaps 45,49. Fresh worlds 86400 onward, eight offset angles, gaps 43,48,49, three seeds and both floors. Score the source-axis sign 80 ticks later. Include fed, tired, blocked, single and quiet controls. Park the separate direction-selective ideal comparison after its signed-zero serialization check tripped.
