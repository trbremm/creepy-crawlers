## 2026-12-11 17:15 — Live integration trades reflex pulses for contact and feeding outcomes

Ran the live four-arm feeding world and the three-hinge MuJoCo bench.
Both used the existing frozen contact reflex. Commands actuated the
live game and were replayed on unchanged traces in the bench.

```sh
node walk/tentacle_toy/multi/contact_integration_game.mjs walk/results/tentacle_contact_integration_game_20261211.json
node walk/tentacle_toy/multi/contact_integration_fixture.mjs walk/results/tentacle_contact_integration_fixture_20261211_overlap.json
node walk/tentacle_toy/multi/contact_integration_export.mjs walk/results/tentacle_contact_integration_game_20261211.json walk/results/tentacle_contact_integration_fixture_20261211_overlap.json docs/tentacle/contact_integration_replay.json
```

### Touch gap and release

The moving sphere pressed a capsule for fourteen 20 ms ticks. It
remained in contact during two masked touch readings. Both
touch-confirmed rules carried effort through both readings in all
six trials (two sides, three strengths). At physical release, the
falling-load rule cleared its sensory charge that tick. The plain
and confirmed capacitors took eight or nine ticks to fall below
threshold. The frozen motor cell still emitted four post-release
pulses in all three modes. Sensory release and motor completion
remain separate in this fixture.

### Handoff between adjacent segments

| Handoff rule | Slides with earlier commands | Adjacent same-side taps linked |
|---|---:|---:|
| Independent | 0/6 | 0/6 |
| Same direction within one tick | 6/6 | 6/6 |
| Overlap required | 4/6 | 0/6 |

Slide commands moved one tick earlier at the receiving sections
when the overlap worked. The weakest two slide runs lacked
simultaneous above-threshold touch and gained nothing from the
overlap rule. Neither transfer rule linked the separated or
opposite-direction tap controls. Overlap is a local continuity
cue. Two simultaneous contacts in the same direction were outside
the fixture set.

[Raw first handoff screen](../../walk/results/tentacle_contact_integration_fixture_20261211.json) ·
[Raw overlap fixtures](../../walk/results/tentacle_contact_integration_fixture_20261211_overlap.json)

### Live feeding

Each row pools three matched worlds with eight prey offered per world.
Every run lasted 24 seconds. Contact time is the duration for which at
least two arms were touching. Episode duration is the interval until
all arms separate. Pulse counts include every command, including ones
after a local contact ended.

| Touch | Rule | Pulses | Arm contact (s) | Median episode (ticks) | Catches | Deliveries |
|---|---|---:|---:|---:|---:|---:|
| Native | Raw | 609 | 6.22 | 2 | 24 | 13 |
| Native | Buffered | 500 | 8.46 | 3 | 20 | 6 |
| Native | Confirmed load | 374 | 4.72 | 2 | 19 | 4 |
| Native | Release-aware | 360 | 5.66 | 2 | 16 | 7 |
| Masked gaps | Raw | 836 | 9.44 | 2 | 26 | 10 |
| Masked gaps | Buffered | 435 | 8.84 | 3 | 21 | 7 |
| Masked gaps | Confirmed load | 369 | 5.66 | 2 | 16 | 7 |
| Masked gaps | Release-aware | 570 | 6.04 | 2 | 20 | 8 |

With native touch, raw delivered 5/4/4 objects in worlds 11/29/47.
Release-aware delivered 2/0/5. With masked touch, raw delivered
4/3/3 and release-aware 3/2/3. Confirmed load reduced contact time
and pulse count in both conditions in aggregate. The pulse reduction
did not imply faster clearance of each contact or better feeding:
median episodes matched raw, and all three filtered modes had fewer
deliveries in both conditions. Native touch with confirmed load
bridged 403 joint ticks, of which 45 still reported contact at that
joint. Under the gap mask it bridged 519, of which 150 reported local
contact. Other joints may have been in contact, as the MuJoCo
constraint torque can carry distal loads.

The controller used constraint torque divided by a fixed 0.1 m lever as
a load estimate. It inherited the same frozen response cell in each
condition with motor acceptance and relief in the game. The live test
did not transfer charge between segments. The overlap data came from
the controlled replay.

[Raw game trials](../../walk/results/tentacle_contact_integration_game_20261211.json) ·
[Interactive replay](../../docs/tentacle/contact-integration.html)
