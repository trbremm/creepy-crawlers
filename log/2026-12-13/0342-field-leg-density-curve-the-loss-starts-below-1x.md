## 2026-12-13 03:42 — Field leg density curve: the loss starts below 1x


Follows LOG 2026-12-13 (mixed-density leg results). `leg_field_half2_s3`, every leg, only the legs off 1x, legs-turn bug, worlds 500000–500009 (`SPECS=toy SWAP=legs LEGPART=leg_field_half2_s3 MODS=legs WBASE=500000 OUT=_w5`), food A / C (B):

| density | ½x | ¾x | 1x jittered cloud | 1x exact sample | 1.5x | 2x | 3x |
|---|---|---|---|---|---|---|---|
| field leg | 5.3 / 5.9 (3.5) | 6.2 / 6.0 (3.7) | 11.6 / 11.0 | 11.6 / 12.4 (8.8) | 9.0 / 9.8 | 10.1 / 10.5 (6.5) | 10.9 / 11.3 (8.0) |
| shelf legs | 0.9 / 0.0 (0.5) | 1.4 / 0.4 (0.6) | | 13.3 / 11.3 (9.4) | | 4.8 / 3.6 (3.7) | 6.6 / 3.4 (2.9) |

**Reading.** The field leg is not hurt by jitter (1x cloud = 1x exact) and loses little above 1x, but loses half its food as soon as the density drops below 1x: ¾x (12 points per ring) is no better than ½x (8). So this is not a gradual "too few points" effect. Candidates: aliasing of the leg's sharper activity pattern when a ring is sampled more coarsely than it was mostly trained at (the school's density mix is 0.5–3, most weight ≥ 1 until the last two generations), or the field input slices (the leg hears its own swing angle and lift through a ring that thins too). Next: put only the leg's field input slices below 1x (part slices at 1x) and the reverse, to split the two.
