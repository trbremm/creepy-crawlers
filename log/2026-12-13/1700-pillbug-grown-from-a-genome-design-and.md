## 2026-12-13 17:00 — Pillbug grown from a genome: design and predictions

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L117 At growth, carry what the small self learned only where it differs from the grown genome, then practise: in the live bug (½x → 1x leg) that gate reached the learned-at-1x ceiling in a weak and a 
  lesson L118 A whole creature resampled at any density (or jittered at 1x) starves, but lives again if every part settles its links toward its own 1x self after one remembered day: 76-97% of the exact bug's f
  lesson L140 A checker and a builder judge form, not meaning: a trained front door turned "every 100 ticks" into a 10-tick genome that CUE and the grower passed (7-9 of 50, 3 seeds). **Do:** confirm a model's
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Owner (16:58): "RESEARCH: create the pillbug again, but try to use genome and self growing brain. Use relevant new findings on cognition and information theory from the project". Session claude:in2zza, working alone (manager, coordinator and treasurer are one agent). Follows LOG 2026-12-13 16:45 (the designed pillbug, PR 339).

**Question.** How much of the pillbug's brain can be grown or learned during its life from a small genome, instead of written, and does that brain get home as often as the hand design and the designed one?

**Lookup.** `python lookup.py genome grow molt sleep settle beat`: L117 (carry at growth only what differs from the grown genome, then practise), L118 (settle after a resample), L140 (a checker judges form, not meaning), L142 (a beat is ring sizes plus re-entry), L144 (a cost moves a choice only through a sense of its cause; measure a card's costs). library/GROWING.md's open items used here: "live learning itself" (no part learns from its own residual during life yet), "growing strips in length", "forgetting rate". vernier/README.md: a seam ring makes a beat on half the cells.

**Design** (`pillbug/genome.json`). The pillbug is born with:

1. The six want lines the designer wrote with the **typed** cost table, the version that starved on gravel (0 of 18). The costs in it are a prior belief, not the truth.
2. A beat gene, "Flash every 16 ticks". `volumes/genome.py` grows it into a ring of 8 cells with a sign seam. Placed on a half circle and read as a dipole, the ring is the phase arrow the legs follow, so it replaces the hand-written phase counter. (Seam as operation: the spark comes back negated, which reads as the other half of the circle.)
3. A **cost memory** that learns while it lives. Tiredness is now a sense (it was missing from my card): the drop of the reserve per metre moved is the felt cost of the gait and ground it is on. Each (gait, ground) rate starts at the genome's belief, worth 0.1 m of experience, and follows what is felt. Over 10 m travelled a learned rate fades back to the genome ("return to the genome", GROWING.md). The gait rule is the designer's arithmetic on these learned rates.
4. A **stone memory** that grows. The turn-away signal is kept on a strip where age is distance (L102) and read as a clipped sum. The strip is born with 0 cells, which is the designed pillbug. It grows by 4 cells (budget 64) when a stone is touched again within a second of the last touch and the memory of that touch had run out: a surprise that the memory was too short.
5. Arousal: the urge to move is the need for cover itself (the second sense my card missed).
6. Molts: the board is sampled at 8, 16, 32 and 48 points. What was learned lives in four rates and a strip length, not in per-point gains, so L117's gate reduces to "carry the memory where it differs from the genome".

Typed by a person: confidence 0.1 m, horizon 10 m, strip step 4, budget 64, retouch window 50 ticks, beat 16. Not tuned on the test worlds; a horizon sweep is run on other worlds (2003, 2111, 2221).

**Arms on the same 432 trips** (6 arenas x 4 densities x worlds 1301-1811 x 3 boards, motor bill): hand, designed (measured costs), **grown-naive** (every trip starts from the genome) and **grown-lived** (a childhood of 6 trips, one per arena kind on worlds 2003-2221, at 8 points; then the memory is carried through the molt into each test trip, where it keeps learning). Controls: learning off (the genome's belief only, which is the typed design plus the clock), strip growth off, memory wiped at the molt.

**Predictions.**

- G1. Grown-naive survives its first gravel where the typed design starved: at least 15 of 18 on the gravel crossing, paying 0.1 to 0.3 more reserve than the designed pillbug for the lesson.
- G2. Grown-lived matches the designed pillbug within 2% energy on smooth, mixed and gravel and arrives on at least 424 of 432.
- G3. A failure I expect: slopes. Climbing raises the felt cost of rolling on smooth ground and no sense tells the bug why (L144), so after a climb it may believe rolling is dear and walk on the flat. Hills and ramp energy more than 5% above the designed one.
- G4. The stone strip grows to 20-50 cells on stones and to 0 elsewhere; stone contacts fall below the designed pillbug's 46 per trip. I do not know whether it reaches the hand design's 39.
- G5. The grown clock walks as well as the hand counter: gravel (all walking) arrives 18 of 18 with the walking cost per metre unchanged.
- G6. Wiping the memory at the molt costs energy on mixed and stones (the gravel lesson is paid again); carrying it costs nothing.
- G7. Horizon: short (1 m) pays the gravel lesson repeatedly; infinite keeps a slope's false lesson. A middle value is best.

**What would change my mind.** If learning off does as well as learning on, the cost memory explains nothing. If the lived bug is no better than the naive one, one trip already teaches everything and "childhood" is decoration.

**Budget (treasurer).** No offline training at all. Probes are seconds. Stop when the four-arm table, the controls and the grown-versus-written list exist.
