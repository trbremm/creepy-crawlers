# Physical octet run — halted

Owner asked to run the real BOLT and confirmed supervised shoebox containment. SB-978B, 4.1 V, off charger. [Passive preflight](../../results/2026-12-16/octet-still.jsonl) · [Trial](../../results/2026-12-16/octet-physical.jsonl) · [Sensor-only follow-up](../../results/2026-12-16/octet-after.jsonl)

The [adapter](../../sphero/octet_roll.py) checked the saved 32-volume board hash. Three internal ticks per nominal 100 ms velocity update slowed the simulation clock to fit the host. The baseline held delivery at zero. All 11 requested vectors replayed exactly from measured velocities. The powered commands were 1 at 185°, stop, 1 at 188° in device coordinates. The next frame reported 138.6 mm/s, yaw rate 828°/s and an undecoded collision notification. Speed exceeded the 120 mm/s abort threshold. Both final stop calls returned, the first 0.372 s after first powered send. No automatic repeat. On reconnect all 24 velocities were below 0.20 mm/s.

Only 33 internal ticks ran before abort. Changes due to rolling could not yet propagate through all 32 volumes. No evidence for the twin's drift angle, true speed, or what caused the notification. Examine low-unit heading changes and velocity validity before another roll. The exception bypassed the ordinary settling loop, so keep the independent after-check.
