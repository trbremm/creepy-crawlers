## 2026-12-13 03:42 — Field leg density curve: the loss starts below 1x


Follows LOG 2026-12-13 (mixed-density leg results). `leg_field_half2_s3`, every leg, only the legs off 1x, legs-turn bug, worlds 500000–500009 (`SPECS=toy SWAP=legs LEGPART=leg_field_half2_s3 MODS=legs WBASE=500000 OUT=_w5`), food A / C (B):

| density | ½x | ¾x | 1x jittered cloud | 1x exact sample | 1.5x | 2x | 3x |
|---|---|---|---|---|---|---|---|
| field leg | 5.3 / 5.9 (3.5) | 6.2 / 6.0 (3.7) | 11.6 / 11.0 | 11.6 / 12.4 (8.8) | 9.0 / 9.8 | 10.1 / 10.5 (6.5) | 10.9 / 11.3 (8.0) |
| shelf legs | 0.9 / 0.0 (0.5) | 1.4 / 0.4 (0.6) | | 13.3 / 11.3 (9.4) | | 4.8 / 3.6 (3.7) | 6.6 / 3.4 (2.9) |

**Reading.** The field leg is not hurt by jitter (1x cloud = 1x exact) and loses little above 1x, but loses half its food as soon as the density drops below 1x: ¾x (12 points per ring) is no better than ½x (8). So this is not a gradual "too few points" effect. Candidates: aliasing of the leg's sharper activity pattern when a ring is sampled more coarsely than it was mostly trained at (the school's density mix is 0.5–3, most weight ≥ 1 until the last two generations), or the field input slices (the leg hears its own swing angle and lift through a ring that thins too). Next: put only the leg's field input slices below 1x (part slices at 1x) and the reverse, to split the two.

**Split test (run right after).** `fieldpart.CloudStrip(m_field=)` lets the port (field) slices and the part slices sit at different densities; `library/bug_density.py LEGSPLIT=field|part`. leg_field_half2_s3, ½x, worlds 500000+, food A / C:
- only the leg's **port slices** at ½x (part slices 1x): **9.2 / 9.2** (1x: 11.6 / 12.4);
- only the leg's **part slices** at ½x (port slices 1x): **2.9 / 3.1** (all at ½x: 5.3 / 5.9).

So the port is fine at ½x (the even rings of 12-09 do their job); the loss is inside the leg's own two part slices. With ¾x as bad as ½x, it is not a Nyquist limit of the H=3 field (12 samples > 7). More likely the averaged input of each point gets noisier with fewer neighbours and the leg, a fast recurrent cell driving the body every tick, amplifies it. Next tests: the part slices at ½x with no jitter, and with twice the link reach, to tell sampling noise from reach.
