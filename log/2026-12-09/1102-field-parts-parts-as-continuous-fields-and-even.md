## 2026-12-09 11:02 — Field parts: parts as continuous fields, and even port rings (fix for low density)


Follows log 1039 (two causes). Design written as the first runs started (the adder results were in before the predictions below were written down); results below.

**Design.** Two geometric fixes, no new hand rule beyond the port's own definition:
1. *Even port rings.* A field slice at density m holds round(16 m) points at EVEN angles (random rotation per slice). Now the default in
   `library/density.DenseStrip` and `library/calib.CalibStrip` below 1x (`EVEN_FIELD=0` restores the old random keep).
2. *Field parts* (`library/fieldpart.py`). A `FieldPart` is a field over its slice: place (r, z) and drive (base) are smooth functions of
   the angle (H = 3 Fourier harmonics, one ring "sheet"), plus the usual B, G, A. Every strip (`CloudStrip`) samples it afresh: round(16 m)
   points at even angles with a random rotation, jitter 0.05, links averaged. Thinning no longer deletes neurons; it samples the same
   field more coarsely. Schools: `library/field_school.py` (relay, arrow adder; `FREE=1` = control: the old 16 free points in the same
   school with even ports), and `FIELD=1` in `library/school.py` (any shelf job; `MS` sets the densities schooled).
   Tests: each job's own test at m = ¼, ½, ¾, 1, 2, 3, 3 fresh clouds each, all jittered (`python library/field_school.py test <job> <parts>`);
   old shelf parts run through the same test (with even port rings).

**Predictions.** Field parts beat the shelf at ½x on chains and the adder, cost nothing at 1x-3x; ¼x (4 points) fails for H = 3
(fewer samples than the 7 a 3-harmonic ring needs: a Nyquist limit), but a 1-harmonic field (needs 3) might hold at ¼x.

## Results (cloud container, 4 CPU; tests `library/results/fieldpart/test_*.json`, 3 fresh jittered clouds per density)

Runs: `JOB=sum SEED=1..3 python library/field_school.py` (3,000 steps, ~4 min); `JOB=sum FREE=1 SEED=1..3` (control: 16 free points,
same school); `JOB=relay SEED=1..4` (4,000 steps, ~9 min); `FIELD=1 JOB=wave_body SEED=1..3 python library/school.py` (4,000, 7 min);
`FIELD=1 JOB=seek VER=_v3 SEED=1..3` (2,000), plus `SHEETS=2 TAG=_L2H3` s1-2 and `STEPS=6000 TAG=_6k` s1; wave with ¼x in the mix
(`MS=0.25,...,3`, H=1 `_H1q` and H=3 `_H3q`, s1). Old parts through the same test (`python library/field_school.py test <job> <parts>`).

| part (seeds) | ¼x | ½x | ¾x | 1x | 2x | 3x |
|---|---|---|---|---|---|---|
| adder shelf sum_avg (3), error | .22-.32 | .10-.15 | .07-.10 | .05-.08 | .05-.06 | .05-.06 |
| adder, 16 free points same school (3) | .24-.38 | .09-.13 | .06-.10 | .04-.06 | .04-.05 | .04-.05 |
| **adder field fsum_L1H3 (3)** | .26-.31 | **.05-.08** | .03-.04 | .03-.04 | .03-.04 | .03 |
| wave shelf (3), followed 12 | 25-33% | 50-56% | 61-100% | 94-100% | 100% | 100% |
| **wave field (3)** | 6% | **94-100%** | 100% | 100% | 100% | 100% |
| relay shelf (3), followed 12 | 19-53% | 61-83% | 67-92% | 72-100% | 92-100% | 92-100% |
| relay field (4) | 6-31% | 42-100% (s2 42%; s1, s3, s4 86-100%) | 64-100% | 83-100% | 83-100% | 83-100% |
| seek shelf (3), error | .22-.36 | .14-.19 | .18-.19 | .14-.15 | .13-.14 | .12-.14 |
| seek field (3) | .36-.70 | .20-.21 | .17-.22 | .18-.20 | .16-.20 | .18 |

Seek variants: 2 sheets .19-.21 at 1x, 6,000 steps .19: no better. Wave with ¼x schooled: ¼x 58% (from 6%) but 24-slice length
drops (52-72% vs 77-100%); H=1 the same as H=3.

**Fruit fly** (perfect eyes, so only the 5 adders change; `ADDERS=part EYE=perfect`; seed 1 MS=0.5,1,2 then killed at 2x for time,
seeds 2-3 MS=0.5,1; 4 worlds each; logs + `fly/results/lowdens/summary.py`). Fruit per 20 s:

| adders | ½x | 1x |
|---|---|---|
| shelf, old random port rings (`EVEN_FIELD=0`) | 8.5 / 12.8 / 12.2 (4 crashes) | 22.8 / 25.5 / 25.8 |
| shelf, even port rings | 23.8 / 15.2 / 16.0 (3 crashes) | same |
| **field adders** (`SUMPART=fsum_L1H3_s{seed}`) | **23.8 / 21.5 / 24.0** (0 crashes) | 24.2 / 23.2 / 24.0 |

**Against the predictions.** Adder and wave: right (3/3, ½x held, 1x-3x as good or better). Relay: mostly (3 of 4 seeds). Seek: wrong,
the field form costs it precision; its ½x fix is the port alone. ¼x: wrong about the reason; H=1 does no better than H=3, so the ¼x
failure is not just too few samples for the harmonics (maybe 4 points per ring are too few links within reach).

**Odd / to watch.** Field parts are always run jittered (also at 1x), shelf parts' 1x in the fly is exact; the fly at 1x is level, not
better. 4 worlds per cell is thin; the ½x gap (8-13 vs 21-24) is far outside world-to-world spread (±3).

**Shelf.** `fsum_L1H3_s1, s3` and `wave_body_field_s1-3` meet their bars (s2 adder misses ½x: .082-.085 against .08) from ½x to 3x and beat the shelf parts at ½x on fresh tests:
marked ready in their datasheets (runtime: `library/fieldpart.CloudStrip`). The current shelf parts stay where creatures use them at 1x;
field parts are the pick for any density. Site: `docs/density/` (live toy, replayed against Python), landing button, journal.

**Next.** The eye (a vision volume with its own sampling) at ½x; field versions of the memory bit and the cells that lost precision
(nangle, follow); why seek does not take the field form (try free points + field mixture); ¼x.
