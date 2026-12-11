## 2026-12-11 10:00 — Capsules deform in live feeding while preserving volume

Ported the two determinant-one shear modes into the outer capsules of the spatial feeding game. Contact force projected into the local transverse axes, times the local axial lever arm, drives shear through a bounded leaky elastic response. The medium surface shown in the 3-D view is the affine material mesh. The contact geometry uses MuJoCo's rounded capsule, with radius solved after its central axis length changes so that it preserves the original volume. The existing sucker acts on this geometry's contacts. Its contact geometry approximates the sheared hemispheres; the rounded proxy does not reproduce the material surface point for point. The rigid-body inertia remains the original inertia.

The first live runs used a stale MuJoCo compiled geom-frame cache. A targeted probe found the displaced capsule failed to make the expected contact. Clearing the same-frame flag and making the broad-phase bounds conservative corrected that. The stand-alone test then gave 0 rigid contacts, 1 sheared contact and 0 after release. See [bench and collider checks](../../walk/results/tentacle_capsule_shear_20261211T090027604Z.json).

Ran `node walk/tentacle_toy/multi/capsule_feeding_probe.mjs <11|29|47> capsule` on the same starts, prey and kicks as the active-twist baseline. Four arms, 16 sections, 24 s per world. Joint compliance stayed off in both conditions.

| Mode | Deliveries by seed | Catches | Slips | Self-contact seconds | Between-arm contact seconds |
|---|---:|---:|---:|---:|---:|
| Rigid capsule, active twist | 4, 3, 3 | 20 | 3 | 9.18 | 7.10 |
| Capsule shear, active twist | 6, 5, 5 | 25 | 4 | 12.62 | 6.14 |

On all three worlds the peak capsule offset was approximately 25.7 mm. Collision proxy volume stayed within 6.67e-16 relative error and material volume is preserved by construction. Deliveries increased in all three worlds of this fixture.

[11](../../walk/results/tentacle_spatial_20261211T085951904Z_11.json), [29](../../walk/results/tentacle_spatial_20261211T085951310Z_29.json), [47](../../walk/results/tentacle_spatial_20261211T085952449Z_47.json). Earlier cache-limited runs are the 085757–085758 files.
