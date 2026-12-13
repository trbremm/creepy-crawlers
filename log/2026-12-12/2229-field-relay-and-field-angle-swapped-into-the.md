## 2026-12-12 22:29 — Field relay and field angle swapped into the critters bug


Follows LOG 2026-12-12 21:42. All runs `library/bug_density.py`, 10 worlds each, raw JSON in `library/results/bug_density/`.

**Each field swap inside its own module** (worlds 300000+, only that module off 1x; old part / field part, A / C / B):
- cord (relay_s* → frelay_L1H3_s*): ½x 11.1/8.9/7.5 → 13.7/12.0/8.9; 2x 10.2/10.3/5.8 → 13.4/11.1/9.6; 3x 9.8/8.5/4.5 → 13.7/11.9/9.7.
- twist (angle_s* → angle_field_s*): ½x 8.6/8.3/7.0 → 13.6/11.3/7.5; 2x 13.5/10.1/8.7 → 12.3/12.5/7.1; 3x 13.6/10.6/8.3 → 12.0/11.9/6.9.
- seek (seek_v3_s* → seek_v3_field_s*): ½x 9.8/10.1/8.9 → 10.4/8.8/5.9. Field seek loses (B, C). Not swapped.
- clock + wave chain (wave_invert_s* → wave_invert_field_s*), module off 1x: 8.5–9.6 / 8.8–10.1 / 5.3–6.2 at every density, but at **exact 1x** 8.4/9.1/5.6 against 13.3/11.9/8.6. Clock ring only (old wave chain): 1x 9.5/9.2/6.0, ½x–3x 9.5–10.6 / 8.4–11.2 / 5.7–7.3. The field clock trades about a quarter of the 1x food for density robustness. Not swapped.
- At exact 1x, twist + cord swapped: 14.0/12.1/9.4 (shelf 13.3/11.9/8.6). A 1x cloud of the clock alone: 3.4/8.0/1.8; of the legs alone: 2.7/1.1/1.5 (both old parts die of jitter 0.05).

**Held-out check of the toy swap** (worlds 400000–400009, never used above; `SPECS=before|toy WBASE=400000 OUT=_w4`). The toy now runs field relay + field angle baked at 1x (`lib.load('<name>@1x')` = `fieldpart.bake`, rotation 0, no jitter); at other densities the same modules are the field parts resampled. relay_s2 (bug C) maps to frelay_L1H3_s3 because frelay s2 misses its own bar.

| bug | before 1x | toy 1x | before ½x / 2x / 3x (twist+cord off 1x) | toy ½x / 2x / 3x |
|---|---|---|---|---|
| A | 13.8 | 14.2 | 9.2 / 11.2 / 10.9 | 14.8 / 15.3 / 15.4 |
| C | 13.2 | 12.3 | 5.0 / 10.0 / 9.6 | 13.0 / 12.5 / 12.9 |
| B | 8.8 | 9.5 | 4.6 / 3.7 / 3.6 | 9.6 / 9.3 / 9.6 |

1x within noise (sd 3–5 over 10 worlds; C −0.9, A +0.4, B +0.7); off 1x the swap wins in 9 of 9 cells. Selection used worlds 300000+, this table only 400000+.

**Field leg school failed** (`FIELD=1 JOB=leg SEED=1..4 STEPS=3000 python library/school.py`, 3 DAgger rounds, ~10 min each): walk ratio .25 (s1), .45 (s2), .02 (s3), .01 (s4) of the teacher's 19.8 m; turn ≤ .25; ready 0/4. Seed 2 walked 85% after round 1 and lost it in round 2: the DAgger rounds destabilise it. Parts saved as `leg_field_s1..4` (not ready).

**Toy.** `python library/export_libbug.py` (libbug_parts.json + js_ref_lib_*), `ARM=leaky FOLLOW=follow_chain_avg_s3 python library/bendsteer.py --ref` (the bend references need the toy's leaky arm; plain `--ref` uses ARM=joint and differs from the JS by design), `cd walk/web && python build.py` → `docs/critters/index.html`, `walk/web/index.html`; `python docs/arena/build.py`. Node checks: libbug_test brain alone ≤ 5e-4, closed loop same food in all 6 runs (C ns6 drifts from tick 1039, as it did before the swap from tick 1061); bend_test all agree; gear, scan, mem tests pass.

**Code.** `library/lib.py`: `load('<field part>@1x')` bakes a field part (what toys run), `meta` strips `@1x`. `library/export_libbug.py`: `BUGS_BEFORE_1212` kept, `BUGS` = field cord + twist. `library/bug_density.py`: `@1x` names resample when their module is off 1x; `SPECS=before|toy`. `library/clock_ring_probe.py`. Pool lead: `debt/pool/2026-12-12-field-relay-and-field-angle-hold-the-legs-turn.md`.

**Scope (pointed out by the thread "Retrofit the critters bug as reference", checked in walk/web/libbug.js line 82):** these bugs turn with their legs (compose.Brain, leg_steer 1), which is the toy's **Turn: legs** mode. The toy's default is **Turn: bend**, where the legs hear no steer (`ls = this.bend ? 0 : 1`, Python `leg_steer 0`): the cord's output is multiplied by zero and the twist's angle part always hears steer 0. So in the default bug the relay swap changes nothing and the angle swap only changes one fixed stroke gain. The result holds for the legs-turn bug. It is a **lead** (one creature, 10 held-out worlds, no second agent yet): submitted to the verification pool; frelay_L1H3 stays not-ready until verified.

**Next.** A leg school that keeps its best round (or a reflex scaffold behind the leg port with a learned replacement); the field clock's 1x loss (amplitude or waveform?); the other creatures that use wave invert and angle (water, hopper).
