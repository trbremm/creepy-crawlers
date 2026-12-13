## 2026-12-13 00:04 — The ball walks from section 9 to 15

[Prediction](../2026-12-12/2356-moving-grip-prediction.md) · [Toy](../../docs/tentacle/index.html) · [Grip](../../docs/tentacle/moving-grip.mjs) · [Muscle and strain sense](../../docs/tentacle/self-sense.mjs)

Press Long reach. The 16-section arm catches the ball at section 9 (one-based), shifts its hold toward the tip six times and delivers at 1.12 simulated seconds. A gold band follows the holding section. This is the selected 22.5° example from the previously used angles. Try again restarts the same live body. Nudge it to disturb the catch. The page offers one current build. The lab retains earlier controls.

The new moving field uses measured contact position and force in the local section frame to excite the existing eight pressure samples per drum cell. A hand adapter spreads the touch over nearby samples. The existing frozen drum and field bend cells supply the new bend target. Actual contact gates the peak search. Object association, contact pressure, opponent load, velocity and capsule shear use simulator feedback. The local coupling, suction scheduling and assignment are experimental handwritten scaffolds. A new learned grip policy has not been qualified.

Planar, depth and twist pairs report their previous differential drive, velocity along it and opposing load. The highest local shortfall on each outer section enters a frozen s2 short strip. Another pair remembers local strain. Slower sampling of the strongest coincident shortfall and strain reduces suction. A new loaded neighbour receives full suction before the previous cup is switched off. A transfer counts only after shared pressure under both cups, switching off the donor and then observing pressure under the active receiver. Gaps and disconnected jumps reacquire without counting. Pressure can remain at the previous section even with its sucker off.

### Live body

One arm, three starting sections and four bearings per distance, fixed weights. Compare the previous global relief arm with the new assembled arm. All motions affect the next sensation. These are matched geometries, not independent training seeds. Near cases include instant deliveries. End at the first delivery, slip or timeout. No long-run fish feeding claim.

| Cases | Deliveries previous → current | Current transfers | Current slips |
|---|---|---|---|
| [Near, previously used angles](../../walk/results/tentacle_transfer_fresh.json) | 12 → 12 | 7 | 0 |
| [Far, previously used angles](../../walk/results/tentacle_transfer_far_fresh.json) | 0 → 2 | 58 | 10 |
| [Near, new angles](../../walk/results/tentacle_transfer_reserved.json) | 12 → 12 | 6 | 0 |
| [Far, new angles](../../walk/results/tentacle_transfer_far_reserved.json) | 0 → 2 | 60 | 10 |

New angles were 11.25°, 101.25°, 191.25° and 281.25°. The two new far deliveries started at zero-based section 9 at 281.25° and 10 at 191.25°. [Same cases with controls](../../walk/results/tentacle_controls_far_reserved.json) gave 0/12 when we zeroed travel at the muscle sense only. With the moving grip and a fixed reduction equal to each completed run's mean relief, 2/12 succeeded, including one different case. That control uses hindsight. No evidence here that adaptive relief beats a good fixed reduction. The previous arm comparison bundles multiple changes.

### Keep the depth filter

Replayed 108 earlier single-section inputs into the existing contact reflex with angle fixed. All 18 intermittent and all 18 dropout inputs fired with the buffered port or any of the three strip readouts. None fired on quiet or joint disturbance. Only 8/18 glances fired with the buffer and 18/18 with each replacement. Held angle prevents travel confirmation. Keep the current filter for depth. This replay is separate from feeding.

### Reproduce

From the root use node walk/tentacle_toy/multi/yield_probe.mjs --transfer --reserved with and without --far. Replace --reserved by --fresh for the earlier angles. Use --controls --reserved --far for the matched motor comparisons. Each history row records tick, relief, summed squared shear, contact, grip site, pending site and confirmed count. Run node walk/tentacle_toy/multi/test_moving_grip.mjs for signed movement checks, both transfer directions, a gap, another object and depth replay. Run python walk/tentacle_toy/multi/self_sense_browser.py to exercise Chrome including restart and mobile width. With --serve it previews the docs on port 8873.

Next watch the ten missed distant deliveries. Check whether the ball passes the end before the hook catches up. Try holding the final receiver through the strain pulse only if that is where it slips.
