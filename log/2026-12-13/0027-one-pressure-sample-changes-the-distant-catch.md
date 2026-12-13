## 2026-12-13 00:27 — One pressure sample changes the distant catch

[Prediction](0024-prediction-for-two-interfering-pressure-signals.md) · [Pressure join](../../docs/tentacle/pressure-join.mjs) · [Receiver port](../../docs/tentacle/moving-grip.mjs)

At 0.20 s on the new 198.75 degree catch starting at zero-based section 10, section 12 bears 48.7495 and section 13 bears 11.7181 in the simulator load signal. The ratio is 0.24037. The drum peak is still 12. The previous rule requests 13 at tick 10. Two equal paths wait until tick 11. Both grips later make five transfers. The first delivers at tick 58, the second slips at 71. [Switching only tick 10](../../walk/results/pressure_join_swap.json) makes the old reader slip and the new one deliver. This is one matched causal example, selected after seeing the miss.

Each neighbour contributes amplitude equal to the square root of its load. Its direct copy and a second copy turned by position and by the oriented join add on one side and cancel on the other. Their power is four times the tip-side load and zero on the base side. Reversing the join reverses that advantage. The code uses the exact signed components of the quarter turns. The arm keeps the existing drum peak unless the summed power exceeds current load. This replaces an explicit tip test and 0.2 gain. It still imposes a strict one-quarter threshold and the orientation is chosen by hand. The timing field, gap recovery, pressure sensing, recent donor exclusion and actuator coupling remain as before.

### Exploratory lead

648 isolated phasor comparisons passed, plus physical mirroring, common phase, equal neighbours, seam and end controls. On 24 previously tested near catches all delivered and histories matched. Of two previously tested far sets, development changed from 2 to 1 deliveries and reserved from 2 to 3. The selected Long reach remains six transfers at 1.12 simulated seconds. These meet the predeclared retention criteria, with no net improvement on those cases.

[Near development](../../walk/results/pressure_join_near_development.json) · [Near reserved](../../walk/results/pressure_join_near_reserved.json) · [Far development](../../walk/results/pressure_join_far_development.json) · [Far reserved](../../walk/results/pressure_join_far_reserved.json)

[New far cases](../../walk/results/pressure_join_far_unseen.json), three segments crossed with 18.75, 108.75, 198.75 and 288.75 degrees. The new forward reader delivered 2/12 with 59 transfers. The old selection delivered 3/12 with 59, reversed 2/12 with 37, single path 0/12 with 54. These are matched live simulations on one frozen setup. Reversal changes which catches work. There is no demonstrated feeding advantage. The next uncertainty is whether the moving edge of pressure supplies an earlier signal than instantaneous load.

### Replay

Run node walk/tentacle_toy/multi/test_pressure_join.mjs and node walk/tentacle_toy/multi/test_moving_grip.mjs. Run node walk/tentacle_toy/multi/yield_probe.mjs --direction with and without --far and --reserved in all four combinations. Add --far --unseen to --direction for new matched controls. Use --swap-tick --far alone for the intervention. The earlier --phase regression intentionally supplies the former pressure selector to isolate the timing field. No selection switch is exposed in play.
