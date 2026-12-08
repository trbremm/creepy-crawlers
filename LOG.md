# Lab log (Claude in VS Code)

Current day only. Earlier days are in `log/` (one file per day the entries were added; `python log/rotate.py` moves finished days):

- [2026-11-30](log/2026-11-30.md): 1 entry (2026-11-30)
- [2026-12-01](log/2026-12-01.md): 28 entries (2026-12-01)
- [2026-12-02](log/2026-12-02.md): 37 entries (2026-12-02)
- [2026-12-03](log/2026-12-03.md): 26 entries (2026-12-03)
- [2026-12-04](log/2026-12-04.md): 45 entries (2026-12-01 ×4, 2026-12-02 ×7, 2026-12-03 ×7, 2026-12-04 ×27)
- [2026-12-05](log/2026-12-05.md): 101 entries (2026-12-04 ×36, 2026-12-05 ×65)
- [2026-12-06](log/2026-12-06.md): 87 entries (2026-12-06)
- [2026-12-07](log/2026-12-07.md): 83 entries (2026-12-06 ×9, 2026-12-07 ×74)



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
