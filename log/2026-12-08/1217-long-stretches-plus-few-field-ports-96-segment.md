## 2026-12-08 12:17 — Long stretches plus few field ports: 96-segment bodies of 3-4 long pieces followed exactly in 12-13 of 20


Follows the design in LOG 2026-12-08 (long stretches, before running). Run:
- `CODE=dip NSEG=24 MAXPORTS=1 TAG=_n24 JOB=body|invert SEED=1..3 python ribbon/fieldport.py` (4,000 steps; about 15 minutes each, 4 at a time);
- `CODE=dip [TAG=_n24] python ribbon/fieldport.py long`.

Files: `ribbon/results/field_dip_*_n24.json`, `field_long_dip.json`, `field_long_dip_n24.json`; logs in `ribbon/results/logs/`. 1 run per seed; 20 random bodies per layout (rng 7, the same picks for both part sets).

**Parts trained on 24-slice chains (`_n24`)**, strict / phase-free share:
- 5 of 6 learn; invert seed 1 is stuck again (now in 5 of 5 settings).
- Alone at 96 slices: body 0.52 / 0.54, 0.51 / 1.00, 0.97 / 0.98; invert 1.00 / 1.00, 1.00 / 1.00.
- The 12-slice parts alone at 96: 0.26–0.94.

**96-segment bodies through field ports (`dip`):**

| layout (ports) | 12-slice parts: strict all / pf all | tail phase | `_n24` parts: strict all / pf all | tail phase |
|---|---|---|---|---|
| 2 × 48 (1) | 0 / 3 | −47° | 9 / 16 | −8° |
| **3 × 32 (2)** | 0 / 4 | −33° | **12 / 20** | −6° |
| **4 × 24 (3)** | 2 / 8 | −25° | **13 / 19** | −7° |
| 16 × 6 (15) | 6 / 16 | +3° | 2 / 20 | −16° |

Tail amplitude: 0.62–0.96 for the 12-slice parts, 1.06–1.07 for the `_n24` parts.

**Predictions.**
- L1 held: 5 of 6 learn; 3 of them follow alone at 96 with strict ≥ 0.97.
- L2 held, exactly at the bar: 3 × 32 with `_n24` parts, 12 of 20, against 8 of 20 (10:19) and 6 of 20 (this run's 16 × 6 of 12-slice parts).
- L3 held: with the 12-slice parts, fewer and longer pieces are worse.
- L4 held: 20 of 20 phase-free.

**Reading.**
1. **Length from extrapolating parts, joins only where parts differ: this is the best 96-segment result so far.** 12–13 of 20 bodies are exact (strict), every segment within RMSE 0.25 of the designed wave, the tail on time to within 7° and at full amplitude. Before today the count was 0 of 20.
2. The two kinds of parts suit opposite layouts:
   - 12-slice parts need a port every 6 slices, because the port restores what they lose;
   - `_n24` parts are best in long pieces. With 15 ports they slip to 2 of 20 strict (still 20 of 20 phase-free): they were trained with at most 1 port per chain, so many joins add a little delay each (−16° at the tail).
   Both point the same way: train for the layout you will use.
3. The rule for scaling, as far as this goes: **joins grow with the number of kinds of part, not with length.** 2–3 joins at 96 segments are enough here.
4. Caveats:
   - 1 run per seed;
   - parts drawn from 5 learned parts, and 2 of the 5 `_n24` parts (body s1, s2) are weak alone at 96 (0.51–0.52 strict). Many of the failing bodies may contain these; not checked;
   - invert seed 1 has failed in every setting today. That seed trap needs its own look (screen early and reseed, as the twist tree did).
