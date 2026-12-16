## 2026-12-11 00:01 — Between-arm contact overwhelms feeding and exposes a self-touch school

Ran the [fixed protocol](../2026-12-10/2347-pre-run-factorial-contact-test-for-the-feeding.md) with `node walk/tentacle_toy/multi/collision_probe.mjs <seed>` for 11, 29 and 47 in parallel. Each fixture has six independently scheduled worlds, with all four modes matched within a world. Total 48 one-minute games on the same WASM build, controller, arm poses and prey rules as the toy. All scheduled fish appeared in their assigned slots. Adjacent-link, self, inter-arm and free-prey filter checks passed, and no run reset its MuJoCo clock or showed a non-finite state.

| Fixture | Contact mode | Delivered | Catches | Slips | Escapes | Mean self contact after first release | Mean between-arm contact after first release |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 4 arms, regular | Neither | 87/90 | 88 | 0 | 1 | 0 s | 0 s |
| 4 arms, regular | Self only | 87/90 | 89 | 0 | 0 | 0.38 s | 0 s |
| 4 arms, regular | Between only | 69/90 | 87 | 5 | 22 | 0 s | 48.88 s |
| 4 arms, regular | Both | 68/90 | 87 | 3 | 25 | 5.82 s | 48.24 s |
| 8 arms, crowded and disturbed | Neither | 133/174 | 156 | 3 | 16 | 0 s | 0 s |
| 8 arms, crowded and disturbed | Self only | 144/174 | 164 | 6 | 12 | 6.20 s | 0 s |
| 8 arms, crowded and disturbed | Between only | 29/174 | 109 | 17 | 73 | 0 s | 57.93 s |
| 8 arms, crowded and disturbed | Both | 27/174 | 110 | 15 | 92 | 20.71 s | 57.95 s |

A catch or escape is an event, so a fish can contribute more than once. Contact durations count a tick once if it has an active contact of that type. Initial contact between arms occurred in every world with that switch on. The arms all move in the stock common plane and start pointed toward the mouth.

Between-arm contact failed the pre-logged bar with self-contact on. Both lost to self-only in all six crowded worlds and in five regular worlds, with one regular tie. Crowded, both delivered 17–24 fewer per matched world. Self-only versus neither won four, tied one and lost one in the crowded fixture. Both versus between-only won two and lost four there. The results describe coupling with frozen controllers and a common plane. The busy fixture bundles arm count, prey density and joint disturbances.

The initial batch hit the 2 GiB WASM memory ceiling. The contact binding returns a native vector copy for every access to `d.contact`. The feeding loop now obtains one vector per control tick and releases it after reading all contacts. Reran the full protocol after the fix. Chromium verified the controls are independent at four and eight arms. The toy starts with self-contact on and between-arm contact off.

Raw schedules, kicks, and outcomes: [seed 11](../../walk/results/tentacle_collisions_20261210T225142504Z_11.json), [seed 29](../../walk/results/tentacle_collisions_20261210T225141685Z_29.json), [seed 47](../../walk/results/tentacle_collisions_20261210T225141691Z_47.json).

The owner identified self-touch and reflex attenuation as a school for local cause and effect. The [first-school plan](../../walk/PLAN_self_touch.md) proposes matched self-generated and external pressure, a local motor copy and neighboring skin signals, with feeding reserved for transfer. The [volume guide](../../DEVELOP_VOLUMES.md) now puts the behavior a part would and can produce before the role it should serve in the assembled system.
