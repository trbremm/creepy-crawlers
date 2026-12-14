## 2026-12-11 20:59 — Shearing sensory patches preserves pickup without changing tissue neighbours

Ran 48 matched MuJoCo fixtures across four scenes, three strains,
two contact sides and two indentations. Each condition used the same
collision points and frozen reflex. The sphere slid across three
sections, tapped two adjacent sections on the same or opposite
sides, or delivered separate overlapping taps to two physically
close, nonadjacent sections. The folded fixture places its sections
on separate hinges. It isolates proximity from tissue adjacency.

```sh
node walk/tentacle_toy/multi/sheared_skin_probe.mjs walk/results/tentacle_sheared_skin_20261211_matched.json docs/tentacle/sheared_skin_replay.json
```

The existing capsule proxy preserves volume. We prescribed strain
and compiled the equivalent collision shapes. The carried patch
positions use the affine shear, and their surface normals use
the inverse transpose of that map. The material and spatial
arms share positions and normals. Material handoff uses resting
tissue distance. Spatial handoff recomputes distance between the
active patches in the current pose. Neither rule sees object ID.

### Sliding sphere under nonzero shear

| Sensor rule | Missed section-ticks | Force pickup | Mean bearing error | Section responses | Handoffs |
|---|---:|---:|---:|---:|---:|
| Rigid patches | 38/187 | 75.9% | 16.1° | 22/24 | 0 |
| Positions follow shear | 1/187 | 86.7% | 12.6° | 24/24 | 14 |
| Positions and normals follow shear | 1/187 | 86.7% | 5.9° | 24/24 | 14 |
| Positions and normals follow shear, spatial neighbours | 1/187 | 86.7% | 5.9° | 24/24 | 14 |

Eight sheared slides, three sections each. A section contact was
scored when its measured force reached 2 N in a 20 ms tick. A miss
means the signed pickup failed the 2 N threshold. Bearing error is
the pickup-weighted angular error between the patch normal and
the contact normal. Rigid patches gave 16 wrong-sign sensory ticks.
Both carried-position arms gave zero. No wrong-direction motor
command occurred during the contacts. The fully carried material
arm issued 15 of 22 paired first commands earlier than rigid and
seven at the same tick. The median was two ticks for all modes.

### Separate taps and the fold

The material rule never linked the taps. The spatial rule produced
11 transfers across 12 folded trials, each between different
obstacles. It gained no response or latency advantage on the
straight slides. The rigid, position-only and fully carried
material modes were identical at zero shear. A repeated final
run reproduced the raw fixture data byte for byte.

Moving patches recovered pickup. Carrying the normals separately
recovered bearing accuracy. Preserving tissue neighbours avoided
the cross-fold links. This was a matched sensory replay with
prescribed strain. Reflex commands did not change the recorded
motion, and no living sensor was added to the feeding default.

[Raw first screen](../../walk/results/tentacle_sheared_skin_20261211.json) ·
[Raw matched trials](../../walk/results/tentacle_sheared_skin_20261211_matched.json) ·
[Interactive replay](../../docs/tentacle/sheared-skin.html)
