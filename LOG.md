# Lab log (Claude in VS Code)

**New entries do not go here any more (owner, 2026-12-08).** Each entry is its own file, `log/<day>/<HHMM>-<slug>.md`:
start one with `python log/new.py "Title"`. See the lab-notebook rules in `CLAUDE.md`.

- Read the log in order: `python log/show.py` (index of every day) and `python log/show.py <day>` (one day, in time order).
- Days up to 2026-12-07: `log/<day>.md`, one file per day. From 2026-12-08: the folder `log/<day>/`, one file per entry.
- Anything below was appended here by a session that started before the change; `python log/rotate.py` moves it into `log/<day>/` once its day is over.


## 2026-12-08 05:12 — Mirror-paired twist tree, arm D with six more seeds: design and predictions (before running)

**Owner** (choosing option 1 of the 2026-12-07 21:57 entry): six more seeds of arm D, to see how often the good motif (seed 2) appears.

**Run.** `PAIR=1 PHASE=1 UNIQ=1 DIR=0.25 GEO=hyp SEED=<4..9> python ribbon/tree/twisttree.py`, 6 in parallel, 4,000 steps, same test trees as before. No code change.

**What 2026-12-07 21:57 suggests:**
- the seed picks the motif;
- the good seed was already at .94 / 1.00 of training trees all right at steps 1,000 / 2,000, against .58–.59 / .58–.78 for the weak ones;
- weak seeds fail plain OR in a fixed way (every "off" with ≥ 4 leaves below is called "on").

**Predictions:**
- **Q1.** Of seeds 4–9, between 1 and 3 reach ≥ .95 every node right at depth 3. Over all 9 seeds of D, that gives a rate of about 1 in 3. 0 of 6 would mean seed 2 was lucky; 5 or 6 of 6 would mean seeds 1 and 3 were unlucky.
- **Q2 (a screen for parts).** The training score at step 2,000 sorts the seeds: every seed that passes Q1 is at ≥ .9 there, and every seed below .9 there fails Q1.
- **Q3.** Every seed that fails Q1 fails plain OR with the same "off above height 1" pattern, depth-3 plain all ≤ .90.

## 2026-12-08 05:34 — Plan for the next basic volumes saved (`ribbon/PLAN_basic_volumes.md`); owner: Game of Life is not a target any more

- **Owner:** Game of Life "doesn't match the strong suit of this method" (told to the composition thread). Its lessons are kept and carried to shape-matched parts: latching, cross-talk at joins, and that a part must follow its current input (the composition thread's `track` training is the same cure as the twist tree's worst-start term).
- **Owner asked which basic volumes come next.** Saved as a plan, nothing started:
  1. **One ring, two jobs.** With an even number of seams it is a memory bit with write control; with an odd number, a clock (ring oscillator). Adding a seam turns a memory into a clock.
  2. **The curved tree run downward:** a decoder / router.
  3. **A flat torus:** position memory and path integration.
  4. **A delay line:** low priority; travel round the loop was already tested in `loopmem.py`.

  Order 1 → 2 → 3, under the bar "exact at the trained size in every seed".

## 2026-12-08 05:45 — Arm D with nine seeds: 5 of 9 reach the bar at 8 inputs; the failures are one family that a step-1,000 screen separates; still not exact in every seed

**Run.** As 05:12: `PAIR=1 PHASE=1 UNIQ=1 DIR=0.25 GEO=hyp SEED=<4..9> python ribbon/tree/twisttree.py`, 6 in parallel, about 30 minutes. Results `ribbon/tree/results/twist_hyp_a0.7_s<s>_phase1_dir0.25_uniq1_pair.json`, logs `ribbon/tree/logs/twist_hyp_<s>_phase1_dir_uniq_pair.txt`. Same test trees as every earlier arm (200 per depth).

**All nine seeds of D** (every node right, depths 3 / 4 / 5 / 6 / 7; worst start at depth 3; plain OR trees at depths 3 / 7; training trees all right at steps 1,000 / 2,000):

| seed | twisted | worst start, d3 | plain d3 / d7 | training at 1k / 2k |
|---|---|---|---|---|
| 1 | .735 .465 .185 .005 0 | .72 | .880 / .170 | .59 / .58 |
| 2 | **.995 .97 .86 .755 .535** | .99 | 1.00 / 1.00 | .94 / 1.00 |
| 3 | .815 .52 .245 .03 0 | .815 | .880 / .170 | .58 / .78 |
| 4 | .79 .68 .29 .05 0 | .82 | .880 / .170 | .53 / .58 |
| 5 | **.99** .85 .685 .465 .205 | .995 | 1.00 / .94 | .86 / .92 |
| 6 | **.99** .87 .665 .44 .18 | .995 | 1.00 / .94 | .91 / .94 |
| 7 | **.975** .83 .55 .37 .07 | .965 | 1.00 / .94 | .81 / .86 |
| 8 | **.995** .91 .78 .56 .345 | 1.00 | 1.00 / .99 | .92 / .97 |
| 9 | .935 .845 .70 .55 .23 | .985 | 1.00 / .94 | .81 / .89 |

**Predictions (05:12):**
- Q1 (1–3 of seeds 4–9 reach ≥ .95 at depth 3): **FAILED, on the good side.** 4 of 6 pass (5, 6, 7, 8); 9 at .935 just misses; 4 fails. Over all nine seeds of D: 5 of 9 pass.
- Q2 (training score ≥ .9 at step 2,000 sorts the seeds): **1 error in 9.** Seed 7 passes from .86. Every other seed is sorted right, seed 9 (.89, fails) included.
- Q3 (every failing seed shows the "off above height 1" pattern on plain trees): **held for 3 of 4.** Seeds 1, 3, 4 have exactly the same plain scores (.880 .770 .625 .330 .170). Seed 9 does not (plain 1.00 at depth 3); it misses at depth 3 for another reason.

**Reading.**
1. **Two families.**
   - **3 of 9 seeds (1, 3, 4) never learn to pass "off" above the lowest level.** They are clearly separated early: training score ≤ .59 at step 1,000. Every other seed is ≥ .81.
   - **The other 6 reach .935–.995 at 8 inputs.** Five of them are at the bar. Four of these share one smaller fixed pattern on plain trees (exactly 1.00 .995 .99 .95 .94), so another rare case is still missed at height.
2. **So a recipe for the part:** train, look at step 1,000, and restart any seed below .8. Among the six seeds that survive that screen, 5 reach the bar at 8 inputs. On these nine seeds the recipe is about 5 in 6. That is not "every seed", but it is the first twist-tree recipe that gives exact parts more often than not.
3. **Growing remains a bonus, not met:** at 128 inputs the passing seeds give .07–.535.
4. Worst start is within .03 of the plain start in 9 of 9 seeds at depth 3 (seed 9 is better from the worst start: .985 against .935). No volume remembers its start.

**Next (owner to choose):**
- the PARTS.md line for the twist tree: "near ready with a step-1,000 screen";
- attack the "off" family directly (makes the screen unnecessary);
- or move on to the basic volumes plan (`ribbon/PLAN_basic_volumes.md`).

9 runs.

## 2026-12-08 06:11 — Documentation checked and organized: new ROADMAP.md, CLAUDE.md map brought up to date, PARTS.md updated

Owner: "check and organize our documentation and future plans".

**Found:**
- `CLAUDE.md` still described the 11-30 spatial-arithmetic experiment as current. Its folder list covered only `ca/`, `arith/` and `swarm/`; `ribbon/`, `walk/`, `cog*/`, `tissue/`, `rings/` and `docs/` were missing.
- Plans were spread over five files with no index:
  - `ribbon/PLAN_basic_volumes.md`;
  - `ribbon/tree/PLAN_twist.md`;
  - `walk/PLAN_flight.md`;
  - `tissue/PLAN.md`;
  - an uncommitted `ribbon/turing/PLAN.md`.
- `PARTS.md` still gave the twist tree's best as ".97, 1 seed".

**Changed:**
- **New `ROADMAP.md`:**
  - the goal;
  - the decisions in force, each with its date and source;
  - a table of every plan with its status;
  - the seven lines of work with their status;
  - cross-cutting questions.
- **`CLAUDE.md`:**
  - "What is here" and "Current experiment" are replaced by "Where to find things" (roadmap, parts, logs, review, site) and a map of every folder;
  - key findings 6–10 added (shape matching, seams as operations, the port, following the input, the seed picks the solution);
  - four working rules added at the end (predictions first, stamps from the clock, the shared main branch, where plans live);
  - "Machine", "Setup" and the working agreement are unchanged;
  - every file named was checked to exist on `main`, except `compose.py`, now noted as living only on the composition branch.
- **`PARTS.md`:**
  - the twist-tree row updated to the nine-seed result;
  - the phase-code row notes dual rail;
  - a new requirement row, "follows its input";
  - a pointer to `ROADMAP.md`.
- **`ribbon/tree/PLAN_twist.md`:** a status line (section 3 done).
- **`ribbon/turing/PLAN.md` deleted** (owner: "The Turing plan has been picked up in a different way, you can remove this one"). It had never been committed. The roadmap notes that it was picked up elsewhere.

**Left alone:**
- other sessions' untracked folders (`sprite/`, `walk/climb/`, `walk/nest/`, run files);
- the composition branch.

**Merged with `main` before pushing.** It brought the 06:00 and 06:10 site entries, the topology test, and the owner's change that drops the reviewer step. `CLAUDE.md` merged cleanly. My new lines were then aligned: `REVIEW.md` is history only, and the site history is in `docs/notes/` (`CLAUDE.md`, `ROADMAP.md`). The `LOG.md` conflict was resolved by keeping both sides.

## 2026-12-08 05:57 — Site landing page now links every page

**Owner:** "update the landing page to point to the other pages". The landing page (`docs/index.html`) linked only critters, tentacle, catalog and lab; the four `docs/volume/` pages (viewer, clustering passes, looping volumes, seams) were reachable only from each other.

**Change.** `docs/index.html`: new "Every page on this site" box under the demo buttons, one line per page (8 pages), same palette and panel style as the chapter list; footer date to 2026-12-08. `docs/README.md`: lists the other pages and says to add a line to that box for any new page. No results changed.

## 2026-12-06 ~18:00 UTC: topology test (owner picked it): sheet follow-ups + lesions of the reach-feel-grab arm (branch `claude/topology-test`) (merged 2026-12-08)
- Predictions first: `cog_smallworld/PREDICTIONS_topology.md`. Write-up: `cog_smallworld/RESULTS.md` parts 3 and 4. Cloud CPU.
- **Sheet** (`cog_smallworld/smallworld.py`, new lobes NEARS1 and R40; same recipe, seeds 0-2): 9-exam mean NEARS1 (moved read-out + the same 2 random long links as S1) 0.131 / 0.122 / 0.108, mean 0.120 (NEAR alone 0.141, F2 0.120, V6 0.118); R40 (ordered sheet, 40 settles) 0.192 / 0.201 / 0.231, mean 0.208 (20 settles: 0.191), with a long early stall in every seed. Long links help beyond input -> read-out distance (they don't shorten NEAR's paths); more settles do not help. P-T1, P-T3 held; P-T2 failed.
- **Arm** (`walk/tentablate.py`, `walk/tentdialprobe.py`, `ABL` env added to `walk/tentglue.py`, default off): see LOG_tentacle.md, same date.
- Next: retrain-without-part ablations for the arm (costly); a dial fed only by size; a learned fold for the arm's long links.

## 2026-12-08 06:02 — Site: the landing page explains the method; the history moves to `docs/notes/`

**Owner:** "I want the landing page to explain the method more than the history of the development, that should be in a separate page".

**Change.** `docs/notes/index.html`: the old landing page (map + chapters 1–13), unchanged in content, with paths fixed for the subfolder and a link back. `docs/index.html`: rewritten as a method page in eight sections (neurons in space; one shared rule; shape does part of the work; schools; parts, ports and operations; composing; how training works; what is still by hand), with a five-step schematic, the demo buttons and the "every page" box (now 9 pages, with the notes). Numbers on it are copied from the notes and `PARTS.md`; no new results. Back links in `catalog/` and `lab/` now say "the method". `docs/README.md` updated.

## 2026-12-08 06:12 — Site: a Home button on every sub-page

**Owner:** "Every sub page should have a home button".

**Change.** The same small "Home" pill (house icon, site colours, dark-mode aware) added at the top of all 9 sub-pages: `notes/`, `catalog/`, `lab/`, `volume/` (viewer, passes, ribbon, seams), and the two full-screen demos `critters/` and `tentacle/`. On the demos it sits inside the title line so it adds no height to the fixed-height layout; there it links to the absolute site URL, and the same edit went into the sources `walk/web/index.html` and `walk/tentacle_toy/web/index.html` so the copies in `docs/` stay identical. Checked in Chromium at 1200 and 390 px wide.

## 2026-12-08 06:16 — Site: seams get their own section high on the landing page

**Owner:** "I want seams to be more prominent in the landing page."

**Change.** `docs/index.html`: a "Seams" section right after the method diagram (first in the section list), with an animation, four facts with their seed counts, the limits, and a large button to `volume/seams.html`. The parts table's seam row now points to it. New `docs/media/seams_place.gif` (149 KB): 100 frames captured with Playwright from step 8 of `volume/seams.html` ("A seam is a part you can place": the real trained weights with 0, 1, 2 and moved seams), scaled to 466 px. Numbers are copied from the claims table on `seams.html` (log/2026-12-07 04:53, 09:26, 09:49); nothing new was run.

## 2026-12-08 05:20 — Stages 4–5, track and gap arms done (owner's PC); all pushed

Run on the owner's PC in the `cc-compose` worktree, 6 jobs at a time, 1 thread each: stage 4 (9 `std` schools), stage 5 (12 compositions, `std` and `own`, with `merge_delay` fields), `run_compose_track.sh` and `run_compose_gap.sh` (TS=16,24; gap also ZV=2.4 GAP=0.95). All 84 jobs finished by 04:09. Every line: `ca/results/compose_summary_1208.txt`; logs in `ca/results/logs/`. One run per seed, 3 seeds per arm. (Side note: on 12-07 the stage-2 runner was briefly doubled; duplicate copies were killed, the oldest kept; results are deterministic per seed.)

**Schools** (% wrong at 16 settles; seeds 1 / 2 / 3):
- std: Life 0.002 / 0.000 / 0.000; fromcount 0.003 / 0.012 / 0.018; count 1.64 / 0.81 / 0.98. Late test of the std Life parts: 22.8% at k = 2, 4, 8, i.e. **they latch completely**.
- track: Life 0.44 / 0.09 / 0.20, late 0.42–0.49 / 0.03–0.07 / 0.10–0.26; fromcount ≤ 0.04, late ≤ 0.05; count 0.49 / **18.2 / 16.7** (2 of 3 failed).
- gap: **all failed**: Life 13.6 / 21.9 / 8.9; fromcount 8.8 / 3.3 / 21.8; count 20.8 / 26.6 / 26.6.

**Compositions, T1 Life → Life** (% wrong at 24 settles, seeds 1 / 2 / 3):

| arm | hand-off | join | join + delay | delay + port only | glue |
|---|---|---|---|---|---|
| shared | 0.01 / 0.03 / 0.003 | 33.8 / 65.0 / 20.8 | – | – | 8.9 / 20.5 / 20.0 |
| own | 0.01 / 0.02 / 0.14 | 33.7 / 27.0 / 22.7 | 23.7 / 22.5 / 21.9 | **0.04 / 0.22** / 17.2 | 20.5 / 20.5 / 10.3 |
| std | 0.006 / 0.0 / 0.0 | 20.5 / 20.5 / 20.5 | 22.8 / 19.1 / 21.5 | 1.46 / 0.94 / 0.72 | 20.6 / 20.5 / **0.0** |
| track | 1.34 / 0.47 / 1.20 | 23.0 / 54.2 / 63.2 | 34.4 / 36.9 / 66.1 | **1.60 / 0.55 / 1.39** | **1.30 / 0.48** / 23.5 |
| gap | 20.6 / 20.4 / 20.2 (parents failed) | 40.9 / 26.6 / 20.5 | 29.1 / 22.9 / 25.6 | 30.6 / 24.5 / 23.0 | 20.5 / 23.9 / 26.7 |

**T2 count → fromcount:** hand-off own 27.1 / 1.21 / 0.74, std 4.24 / 2.55 / 2.65, track 1.51 / 22.3 / 29.0 (weak counters in seeds 2, 3). Join 21.6–77.8 in every arm and seed. Delay + port only: own 34.4 / **1.27 / 1.04**, std 23.9 / 29.0 / 12.5, track **1.45** / 24.1 / 21.5. Glue: own 2.3 / 22.3 / 0.32, std 2.6 / 9.5 / 0.98, track 0.70 / 20.8 / 3.8. Gap: everything ≈ 22.3 or 77.7 (parents failed). Membrane never better than all-dead in any arm (13.4 at best).

**Predictions:**
- S1 (std join ≥ 3 points better than shared in ≥ 2 of 3 per task): T1 2 of 3, but only by falling to "all dead" (20.5); **T2 0 of 3 (worse: 67.8 / 31.6 / 77.8 vs 24.0 / 22.4 / 20.6). Failed.** S2 (std join not at hand-off): held, 6 of 6.
- K1 (track schools learn and follow late input): **held**, Life and fromcount 6 of 6 (≤ 0.44% and late ≤ 0.49%). Count failed in 2 of 3.
- K2 (T1 track join within 1 point of hand-off): **failed, 0 of 3** (23–63%). K3 (T2): failed, 0 of 3.
- G1 (gap schools learn): **failed, 0 of 6**. G2: untestable (parents failed).
- G3 (track: join far from hand-off, delay + port only within 1 point): **held for T1, 3 of 3** (1.60 vs 1.34, 0.55 vs 0.47, 1.39 vs 1.20); T2 only seed 1 has a working counter, and there it holds (1.45 vs 1.51).

**Reading.** Tracking removes latching (the late test drops from 22.8% to < 0.5%), but the plain join still fails in every arm: cross-talk alone is enough to break it. Cutting cross-talk (B hears only A's ports) plus the delay gives a join close to hand-off in all arms with working parents (8 of 9 T1 runs ≤ 1.6%). Tracking also makes glue work (T1 1.3 / 0.48 vs shared 8.9 / 20.5). The geometric insulation tried (sockets 2.4 apart, free points ≥ 0.95 from both planes) stops the parts from learning at all, probably because most free points end up beyond reach of the input board. A softer version (gap 0.5–0.7) or insulation by links (port-only wiring at the seam, as in the diagnostic) is the obvious next test.

## 2026-12-08 05:40 — Track parts with only the port between them join without a delay; asymmetric insulation (`gap2`); predictions

- Check (cloud, no training, track parts of last night; `merged_fn(only_port=True)`, **no delay**; % wrong at 24 settles, seeds 1 / 2 / 3): T1 Life → Life **2.25 / 0.79 / 2.06** (hand-off 1.34 / 0.47 / 1.20); T2 count → fromcount 1.34 / 24.3 / 24.2 (seeds 2 and 3 have the failed counters, 18.2 and 16.7). So once a part follows its input, the delay is no longer needed: **tracking + insulation is enough**, and what is left to solve is insulation that the volume's own geometry provides.
- Why `gap` failed (0 of 9 schools learned): free points ≥ 0.95 from the board are too far to read it. But insulation only needs A's points and B's points to be more than the reach apart: clearance below the output socket + clearance above the input socket > 1.8. It need not be even.
- **New arm `gap2` (`ca/run_compose_gap2.sh`, code: `GAPB`, `GAPT` in `ca/compose.py`):** track training; sockets 2.4 apart; free points ≥ 0.5 above the input socket (close enough to read it) and ≥ 1.35 below the output socket (the port still within reach, at the curve's last band). Joined parts' free points ≥ 1.85 apart (checked on a smoke build: 2.05).
- **Predictions:** G2-1. Life and fromcount schools learn (≤ 0.5% at 16 / 24) in ≥ 4 of 6 (the port is heard only at the far band: real risk). G2-2. Where both parents learn, the T1 zero-glue join (no delay, no mask) is within 1.5 points of hand-off in ≥ 2 of 3.

## 2026-12-08 06:15 — Gait wave along a chain of segment volumes (`ribbon/gait.py`): design, pilots, predictions

- Owner: Life "lacks the strongest suit of our method"; chose (card) "Gait wave along a segment chain". (My first suggestion, adders joined end to end, was already done on main: LOG 2026-12-07 14:52 / 15:08.)
- **New `ribbon/gait.py`.** Parts exactly as `board.py` (open chain of slices, one slice repeated, 16 points, positions learned, distance bands + axis term). One slice = one body segment; one settle step = one tick. A clock drives the head (slice 0, input channel 0 = sin(2πt/P + phase), P = 12–24 ticks random); every slice gets channel 1 = +1. Jobs: `body` (output = the previous segment's wave, LAG ticks later) and `invert` (the same, sign flipped: alternate sides). Nothing ever rests, so a part must follow its input all the time (the condition found on 12-07). **Port**: two copies of a frozen slice of a reference body part trained bare (seed 0), fed channel 1 only; it passes the wave on like a body segment; two slices thick, so parts on either side are ≥ 2 apart (reach 1.6) and touch only through it (the insulation found on 12-07); **labelled** (port slices must show the designed wave, as board.py LABEL=1). Score: a segment is followed when its RMSE against the design, after the wave can have reached it (+6 ticks), is < 0.25; board score = share of segments followed, and whether the tail is.
- **Pilots (reference part only, 1 seed each, in /tmp, not kept):** trained on 6 segments, LAG 2, sine: 6 / 24 / 96 segments followed 1.00 / 0.42 / 0.10 (1,500 steps); LAG 1: 1.00 / 1.00 / 0.28. 4,000 steps: **sine, LAG 1, trained on 12 segments: 1.00 / 1.00 / 1.00 (tail RMSE 0.23 at 96)**; sine LAG 2, 12 segments: 1.00 / 1.00 / 0.60; square wave LAG 2 / LAG 1, 6 segments: 1.00 / 0.83 / 0.22 and 1.00 / 0.54 / 0.14 (a square wave is not restored, contrary to my guess). The error grows slowly along the chain; training on a longer chain slows it a lot. A part takes about 3 minutes (4,000 steps).
- **Chosen:** sine, LAG 1, 12 segments, 4,000 steps (`TAG=_l1n12`). **Run (cloud):** reference, then `JOB=body|invert PORTS=1|0 SEED=1..3` (12 parts; ported parts have one port at a random inner place per batch), then `python gait.py boards`: 20 random boards per condition of 6-segment pieces drawn from the pool (≥ 2 different parts), 24 and 96 segments, joined through ports or directly.
- **Predictions:** W1. All 12 parts learn (all 12 training segments followed) and ≥ 10 of 12 follow at 24 segments alone. W2. Boards of ported parts through ports: all segments followed in ≥ 15 of 20 at 24 segments, and the tail followed in ≥ 10 of 20 at 96. W3. Ported parts joined directly (no port) and bare parts through ports: clearly worse (≤ half the W2 counts). W4. Mixed body / invert boards are no harder than boards of one job (the parts agree on the signal, not on the job).

## 2026-12-08 07:20 — Gait wave: parts carry it, pairs of different parts join once trained against the reference, long mixed bodies still fade (round 1–3, 30 parts)

All runs in the cloud, sine, LAG 1, 4,000 steps, 1 run per seed. "Followed" = share of segments within RMSE 0.25 of the designed wave. Files: `ribbon/results/gait_*.json`, logs `ribbon/results/logs/gait_*`, weights `ribbon/runs/gait_*`.

- **Round 1 (`TAG=_l1n12`, trained on 12 segments, ported parts with 1 port).** Reference: followed 1.00 / 1.00 / 1.00 at 6 / 24 / 96 segments. Parts: 10 of 12 follow alone at 24 (invert seed 1 fails, ported and bare). With a port every 6 segments, 96 segments: body ported 0.31 / 0.48 / 1.00, invert ported 0.02 / 0.23 / 1.00. Random boards (20 per condition, 6-segment pieces, failed parts left out): ported through ports, 24 segments: all followed in 3, median share 0.58; 96: 0 (median 0.12). Bare parts: 0 everywhere. Boards from the two strongest parts only (body s3 + invert s3, 8 boards): 24 segments 8 / 8 through ports (7 / 8 directly); 96: 3 / 8 (median 0.96).
- **Round 2 (`TAG=_l1n24`, 24 segments, 1–3 ports per batch, `MAXPORTS=3`).** Reference: 1.00 / 1.00 / 1.00 (tail RMSE 0.14 at 96). Parts alone at 96: body bare 0.98 / 0.88 / 0.88, ported 1.00 / 0.72 / 0.74; invert bare and ported s2, s3 1.00; **invert s1 fails again** (0.08–0.13: a seed trap). Ported parts with a port every 6 at 96: body 0.76 / 0.99 / 1.00, invert 1.00 / 1.00. **But random boards: 0 of 20 at 24 and at 96** (median 0.38 / 0.06; the round-2 boards file was later overwritten by mistake, the summary is in `results/logs/gait_boards_l1n24.log`). Pair table (A then B, 6 + 6 segments, one port between): only body s2 ↔ s3 join (1.00); every other pair 0.50: the first part is right, the second never picks the wave up. **Each part writes the port in its own code** (the port's read-out is labelled, its other 15 dimensions are not), as main's carry ports before labelling (LOG 12-07 14:52).
- **Round 3 (`PORTS=2`, "sandwich"):** each part is trained between stretches of the frozen reference (2–4 reference slices before it in half the batches, always 2–4 after), so it must read the reference's code at its input and write it at its output. Parts: 6 of 6 learn (invert s1 escapes its trap here); alone at 96: 0.95–1.00. **Pair table: 16 of 16 pairs join (1.00), body with invert, across seeds.** Random boards (20): 24 segments (4 pieces, 3 ports) through ports: all followed in 4, tail in 5, median share 0.94 (directly: 0, median 0.35); 96 segments (16 pieces, 15 ports): 0, median 0.25.
- **Predictions (06:15):** W1 held in part (10 of 12 in round 1). W2 **failed** in rounds 1–2; round 3 reaches 4 / 20 at 24 (needed 15). W3 held (direct and bare clearly worse). W4: held for pairs in round 3 (body / invert mix freely).
- **Reading.**
  - The rule from Life holds here too: parts that follow their input, insulated by a port, join. A port fixes the code only if every part is trained against the same thing on both sides; a frozen reference on either side (sandwich) does that, a frozen slice between copies of the same part does not.
  - What breaks long bodies now is fading: each join adds a little error to an analog wave and nothing restores it, so after 10–15 joins it is gone (the same "no level restoration" that main found in its trees, LOG 12-07 19:08). A part alone carries the wave 96 segments; 15 joins do not.
- **Next options:** (a) train sandwich parts with several joins per chain (reference stretches inside, not only at the ends), so the joins themselves are practised; (b) a restoring port: a reference trained to pull the wave back to full amplitude (e.g. a limit-cycle segment, as the bug thread's ring clock); (c) shorter pieces count: report boards by number of joins rather than length.
## 2026-12-08 06:05 — A bug whose whole controller is trained volume parts: part list and wiring (proposal, before training)

**Owner's ask (via the project chat):** a simple crawler whose controller is built only from trained volume parts, with no hand-written glue beyond ports; it should move purposefully in a simple arena and still work with an added segment, without retraining. New folder `bug/`. Reuses the gait-wave thread's `ribbon/gait.py` unchanged (copied from branch `claude/project-thread-pr6u79`; its parts are not trained there yet, so I train the ones the bug needs with its chosen recipe and will swap in its own when they land).

**Body:** `walk/milli.py` (segments with one leg pair each, friction physics), 4 segments to train, tested at 4 / 5 / 6 / 8. One volume tick = one physics step (DT 0.02 s).

**Hand check first (`bug/handcheck.py`, hand rules only, to pick the teacher rules; not parts).** Alternating gait (left/right and neighbouring segments in antiphase) from an invert wave, LAG 1, period P ticks, with a reflex leg rule (foot down while its wave is > 0; swing back while down, forward while up, pulled to the centre): 4 segments, P 16 / 20 / 24 / 32: 19.2 / 20.0 / 19.0 / 16.1 m in 10 s; 3 segments 21–23 m; 6 segments 12–16 m. Steering by stroke size (inner side's stroke × (1 − 1.5 s)): s = ±0.5 turns 4.6 rad in 10 s, s = ±1 spins on the spot (9.1 rad, 1.1 m). Bending the body joints also steers (2.8 rad at s = 0.5) but more weakly; not used.

**Parts (each a trained volume; 3 seeds each):**

| Part | Shape | In | Out | Trained on |
|---|---|---|---|---|
| **Wave** (gait.py `invert`, ported) | open chain, one slice per segment | head: the clock line | each slice: the previous slice's wave, turned over, 1 tick later | gait.py recipe `_l1n12` (sine, LAG 1, 12 segments) |
| **Clock** | the **same wave part closed into a ring** of an odd number of slices (one more "turn over" per round than an even ring) | a one-tick kick at birth | a steady wave, period ≈ 2 × slices ticks (11 slices ≈ 22 ticks) | nothing new if it works (ring oscillator, PLAN_basic_volumes item 1, clock case); fallback: train the ring on the oscillation |
| **Cord** (relay) | open chain, one slice per segment | head: the steer line | each slice: the previous slice's value 1 tick later, including steady values | gait.py framework, new job `relay` (slow random steps and ramps) |
| **Leg** | short ribbon (2 slices × 16 points) | own segment's wave, own segment's steer, the leg's swing angle and lift | swing and lift speed of that leg | imitation of the reflex teacher above on simulated walks, then corrected on its own walks (DAgger, 2 rounds) |
| **Seek** | short ribbon | 2 food eyes (forage.py eyes, ±45°, 15 m) | steer line in [−1, 1] | imitation of a turn-toward-food teacher (s = clip(2(L − R)), a slow search turn when nothing is seen) |

**Operations used:** **reflect** for the right legs: the same leg part with the wave and steer input gains negated (PARTS.md, operations). Ring closure for the clock.

**Wiring (all through ports; a port here = one part's read-out fed unchanged into another part's input channel, or the two-slice frozen port of gait.py inside a chain):**
- clock read-out → wave head;
- eyes → seek → cord head;
- per segment i: wave slice i and cord slice i → leg part (left) and its reflection (right) → leg muscles; leg angle and lift → back into the leg part.
- The body's wave chain is two pieces joined through the gait port (so the demo contains a chain join).

**Adding a segment** = one more slice of the wave and cord parts plus one more pair of leg parts. Nothing is retrained.

**Arena:** circle of radius 20 m, 10 food items (eaten within 1.5 m of the head, a new one appears elsewhere), 60 s, 30 worlds, the same for every condition. Baselines: straight walker (steer 0), random-turn walker, the same body run by the hand teacher rules (ceiling), and the bug with the seek part silenced.

**Predictions:**
- B1. Every part learns: wave and cord follow 12 trained slices (RMSE < .25) in 3/3 seeds; the leg part walks a 4-segment body ≥ 70% as far as the teacher in 3/3; seek matches its teacher to ≤ .1 RMSE.
- B2. The odd ring oscillates on its own for ≥ 2,000 ticks with a period within 10% of 2 × slices in ≥ 2 of 3 seeds. (Risk: it decays to silence; then the fallback.)
- B3. The assembled bug eats ≥ 2× the food of the straight and random walkers, and ≥ 60% of the hand-teacher bug, in each of 3 seed-matched bugs.
- B4. With 5 and 6 segments (no retraining) it still eats ≥ 2× the baselines; at 8 segments it still walks but eats less (the teacher itself is slower on long bodies: 12–16 m against 19 m).

## 2026-12-08 07:30 — The bug runs on trained parts only: eats as much food as its hand-rule twin and keeps working with 5, 6 and 8 segments, no retraining

**What was built (`bug/`, plan in 06:05).** A millipede body (`walk/milli.py`) run entirely by frozen, trained volume parts joined through ports. Code: `bug/vol.py` (step-by-step ribbon runner; checked equal to `gait.run_t`, max difference 2e-7), `bug/cord.py`, `bug/leg.py`, `bug/seek.py`, `bug/bug.py` (assembly, clock test, arena), `bug/plot.py`, `bug/handcheck.py` (teacher rules only). Logs in `bug/logs/`.

**Parts (3 seeds each unless said):**
- **Wave:** the gait-wave thread's `invert` ported parts, round 1 (`_l1n12`, branch `claude/project-thread-pr6u79`; I trained the same recipe here first and then took that thread's files). Seed 1 fails alone (that thread's result); seeds 2 and 3 follow to 96 segments.
- **Clock:** **no new part.** The wave part closed into a ring of n slices (odd count flips the sign once per round) and kicked once at birth with a half sine of n ticks. `python bug.py clock`, 3,000 ticks (`bug/results/clock_l1n12.json`): seeds 2 and 3, rings of 9 / 11 / 13: period exactly 18 / 22 / 26 = 2n, amplitude 0.99–1.10, no drift. Seed 1 (failed part): silence. The body reference part closed into an even ring with a full-sine kick also keeps time (period n for 16, 20, 24; amplitude 0.99–1.03; 1 part).
- **Cord** (relay, steer line head → tail; `cord.py`, 4,000 steps): all slices followed at 6 / 12 / 24 in 3/3; at 96: .47 / .38 / .88. A held 0.3 arrives at slice 8 as .29 / .41 / .30.
- **Leg** (`leg.py`; 2 slices × 16 points, 4 in, 2 out; imitation then 2 rounds of correction on its own walks, 1,500 steps each): walks as far as its teacher or further in 3/3 (4 segments, 10 s: 20.7 / 20.9 / 21.3 m, teacher 19.9) and turns somewhat more than the teacher (s = +0.5: 5.5–5.9 rad, teacher 4.9). Untrained body lengths: 8 segments 22.5–23.5 m (teacher 15.0). Right legs run the reflected part.
- **Seek** (`seek.py`; 2 eyes → steer): v1 RMSE .067 / .068 / .067 against its teacher on 4× longer sequences, but in the dark it gives 0.06–0.10 instead of the teacher's 0.30 (darkness was rare in training). v2 (`DARK=0.5 SUF=_dark`, dark stretches of 10–60 ticks in half the sequences): RMSE .062 / .068 / .047, dark output .26 / .22 / .28.

**Wiring:** clock read-out → wave head; eyes → seek → cord head; wave slice i and cord slice i → the leg part of both legs of segment i; leg angle and lift → leg part. The wave chain is two pieces joined by gait.py's two-slice port. One tick per physics step (0.02 s).

**The limb port** (asked by the tentacle-porting thread): each tick the body gives a limb y (the wave at its segment, a sine line in [−1, 1], period 16–28 ticks), s (the steer line at its segment, > 0 = turn left), its own swing angle / AMAX and lift 2h − 1; the limb returns swing speed and lift speed in [−1, 1]. Right limbs are the reflected part (input gains on y and s negated). Read-outs are handed over unchanged on the next tick.

**Arena** (`python bug.py arena`, `SUF=_dark` for v2): circle of radius 20 m, 10 food items, eat within 1.5 m of the head (a new one appears elsewhere), 60 s, 30 worlds, the same worlds for every condition. A bug is named by the seeds of its (wave + clock, cord, leg, seek); `3111` borrows wave seed 3 because wave seed 1 failed. Food eaten per minute, mean over 30 worlds (sd):

| segments | 2222 | 3333 | 3111 | 1111 (failed wave) | hand rules | straight | random turns |
|---|---|---|---|---|---|---|---|
| v1 seek, 4 | 7.8 (5.5) | 10.7 (5.5) | 9.7 (6.1) | 0.2 | 13.8 (3.0) | 0.7 | 0.7 |
| v2 seek, 4 | **12.9** (3.3) | **15.0** (2.8) | **14.6** (2.9) | – | 13.8 | 0.7 | 0.7 |
| v2 seek, 5 | 12.2 (4.0) | 13.9 (3.4) | 13.1 (3.3) | – | 12.7 (2.5) | 0.7 | 0.6 |
| v2 seek, 6 | 11.5 (4.0) | 12.9 (3.1) | 11.8 (3.5) | – | 10.5 (2.8) | 0.7 | 0.7 |
| v2 seek, 8 | 8.2 (4.0) | 9.5 (2.9) | 8.2 (3.5) | – | 7.7 (2.0) | 0.7 | 0.7 |

(v1 also at 5 / 6 / 8 segments: 7.4–9.6 / 7.4–7.5 / 6.3–7.1; `bug/results/arena_l1n12_ns*.json`. Baselines and hand rules are the same runs for v1 and v2.) Paths in one world: `bug/results/bug_paths_dark.png` (an earlier v1 version of this figure was overwritten before it was kept; in it the v1 bug ate 7 and then walked out of the arena once no food was in sight).

**Predictions (06:05):**
- B1 (every part learns): **held for the parts trained here** (cord, leg, seek 3/3). The wave part is 2/3 (the gait thread's seed 1 fails).
- B2 (odd ring keeps time ≥ 2,000 ticks, period within 10% of 2n, ≥ 2 of 3): **held**, 2 of 3 and exact; the third is the failed wave part.
- B3 (≥ 2× straight and random, ≥ 60% of the hand-rule bug, in each of 3 bugs): v1: 2× held (≥ 11×), 60% held for 2 of 3 (2222 at 57%). **v2: held for 3 of 3** (94–108% of the hand-rule bug, about 20× the walkers).
- B4 (5 and 6 segments ≥ 2× baselines; 8 still walks, eats less): **held.** With more segments the parts bug matches or beats the hand-rule bug (6: 11.5–12.9 against 10.5; 8: 8.2–9.5 against 7.7), because the leg part walks faster on long bodies than its teacher.

**Odd or worth knowing:**
1. **A chain part is also a clock.** The gait wave part closed into a ring gives the bug's rhythm without any new training. But this is not automatic: the gait thread's round-2 parts (`_l1n24`, trained on 24 segments with up to 3 ports, better chains to 96) are worse clocks (`clock_l1n24.json`): seed 2 decays to silence at rings 9–13, seed 3 holds at ring 9 but jumps to a harmonic at 11 and 13 (period 10.9 and 5.2 instead of 22 and 26); seed 1 failed. A slight loss per slice does not matter in a driven chain but compounds in a ring. So the bug keeps round-1 parts. A "ring test" would be a cheap extra datasheet check for any chain part.
2. **The first failure was a part's training range, not the wiring:** the v1 seek part was never shown long darkness, so its search turn was a third of the teacher's and the bug walked off when food was out of sight. Retraining that one part (no other change) brought the bug from 57–78% to 94–108% of the hand-rule bug.
3. The leg part, taught by imitation, walks long bodies better than its own teacher (8 segments: 23 m against 15 m). Not looked into yet.
4. The arena has no walls or obstacles and the seek part has no wall sense; "moves purposefully" here means finding food and searching when none is seen.

**Next (owner to choose):** obstacles plus an antenna part (and a part that merges two steer lines, so a second sense joins by port rather than by a sum); the tentacle as a limb on the same port; or swapping parts across seeds at random (every bug here is seed-matched except 3111).

30 worlds × 3 bugs × 4 body lengths per arena version; parts 3 seeds each (wave 3, of which 2 work).
