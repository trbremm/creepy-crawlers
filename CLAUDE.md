# Volumetric networks: handoff

This folder continues a long research thread (claude.ai project "Moire AI research"). The owner's stubborn idea is that emergent, regular, multiscale patterns (like moiré) can be turned into tools for machine learning. It has since grown into **volumetric networks**: neurons laid out in space, wired only to their neighbours, with structure (clusters, modules) that can be seen, cut and combined.

The owner wants to understand and *see* the complexity, not ship a product. Explain results plainly and be honest about what fails. Report results with numbers and how many runs/seeds they rest on. Single-seed results have misled us before.

## Machine

ASUS TUF FX505DT, Windows 11: Ryzen 7 3750H (4 cores / 8 threads), usually a GTX 1650 (4 GB). The scripts currently run on the CPU with 1 thread per process (`torch.set_num_threads(1)`), so the fastest route is **several processes in parallel**.

Adding CUDA support (`.to(device)` for the model and batches) is worthwhile for the larger runs. Check `torch.cuda.is_available()` first.

## Setup (PowerShell, in this folder)

```
python -m venv .venv
.venv\Scripts\activate
pip install numpy matplotlib
pip install torch --index-url https://download.pytorch.org/whl/cu121   # CUDA build; plain `pip install torch` for CPU only
python -c "import torch; print(torch.__version__, torch.cuda.is_available())"
```

## Where to find things

- **`ROADMAP.md`**: the goal, the decisions in force, every line of work with its status, and links to every plan. **Start here.**
- **`PARTS.md`**: datasheets of finished and near-finished parts (what goes in and out, where each is exact, how many seeds).
- **`LOG.md`** (today) and **`log/<day>.md`** (earlier days): every run with its numbers. `LOG_arena.md` and `LOG_tentacle.md` hold the logs of two branches merged on 12-06.
- **`REVIEW.md`** (today) and **`review/<day>.md`**: the reviewer's notes.
- **`docs/`**: the project site (GitHub Pages, see `docs/README.md`), including the volume viewer `docs/volume/`.

## What is here (folders)

- **`ribbon/`**: point-cloud volumes whose shape matches the problem. **The main line since 12-07.**
  - Loops and seams for carries (`modadd.py`, `twistadd.py`, `seamfun.py`, `kit.py`), boards joined through the labelled port (`board*.py`), loop memory (`loopmem.py`), shape screens and spectra (`review_*.py`).
  - **`ribbon/tree/`**: curved (hyperbolic) tree volumes: OR and AND/OR trees (`treevol.py`), the twist tree (`twisttree.py`), hand-built trees (`handtree*.py`), sphere volumes (`spherevol.py`).
  - Plans: `ribbon/PLAN_basic_volumes.md`, `ribbon/tree/PLAN_twist.md`.
- **`walk/`**: creatures and toys.
  - Crawlers, snakes and millipedes; the super bug and maze navigation (`superbug.py`, `mazemem.py`, `wireschool.py`); the tentacle (`tentacle*.py`, `tentcontact*.py`, `tentacle_toy/`); the critters demo (`web/`, copied to `docs/critters/`).
  - Plans: `walk/PLAN_flight.md`, `walk/DESIGN_tentacle.md`.
- **`cog/`, `cog_feel/`, `cog_orient/`, `cog_smallworld/`**: cognition schools (rhythm, pitch, same-or-different, permanence, extrapolation, orientation, small-world, folding), each with `PREDICTIONS.md` and `RESULTS.md` where written.
- **`ca/`**: Game of Life volumes (no longer a target, 2026-12-08).
  - `ca.py`: the shared-rule volume (594 weights) and training for Life, HighLife, Day & Night, Seeds.
  - `counter.py`: the neighbour-counting "feature school".
  - `transfer.py`: feature transplants.
  - `spatial.py` + `sparith.py`: spatial arithmetic between volumes (done 11-30 → 12-01; `results/summary.md`).
  - `proxdepth.py`, `clusterpass.py`: links by position.
  - Joining volumes (`compose.py`) lives only on the branch `claude/project-thread-pr6u79`, not yet merged.
  - Best volumes: `runs/tied_life_1_None.pt`, `runs/counter_0.pt`.
- **`arith/`**: long binary addition with a gated, settling 1-D volume (`add.py`; `runs/tied_two_0.pt` with `GATE=1` is the one run that learned it). Superseded by the ribbon loops.
- **`swarm/`**: learning a flock's hidden rule (`sim.py`, `learn.py` with `H=32 POOL=multi MIXL=1`; best net `rulex_1.pt`).
- **`tissue/`**: tissue classification by counting nuclei (paused; `tissue/PLAN.md`).
- **`rings/`**: living rings for a camera stage (done 12-02).

## Key findings so far (details in the logs)

1. **One shared local rule everywhere is the big win.**
   - Life was learned exactly from about 100 example pairs with 594 weights.
   - A per-location volume (152k weights) only blurs the rule; a dense net (526k weights) fails.
   - Shared rules run unchanged on bigger worlds.
2. **Traps:** HighLife (Life plus "born with 6") makes every network learn plain Life and stay there.
3. **Settling must reach a stable resting point.** Long addition worked only with a learned gate, scoring at two settle counts and noise during training (1 of 5 runs). The loops later made this routine.
4. **Flocks:** tracking first, then one shared per-agent rule, works. Raw pixels fail.
5. **Feature transplant:** only a network trained on a general sub-skill (neighbour counting) plugs into every rule with a new read-out, and escapes the HighLife trap.
6. **Shape that matches the problem extrapolates; shape that doesn't, fails** (12-06 → 12-07).
   - Loops learn wrap-round addition at 8 bits and run it at 128.
   - Curved trees run OR from 8 to 128 leaves exactly; flat trees crowd and fail.
   - Bending in ordinary space does not scale; topology and built-in curvature do.
7. **Seams are operations** (12-07). A seam turns a loop's carry over wherever it is placed, and several seams multiply out, in volumes trained with one seam. A twisted tree branch is a NOT.
8. **Parts join through a standard port** (12-07). With the labelled port, separately trained adders and subtractors form random boards exact to 64 bits.
9. **A part must follow its current input** (12-07, two threads). Trained parts latch on what they saw first, which breaks joins. Training on late input or from the worst start cures it.
10. **The seed picks the solution** (12-08). In the twist tree, 3 of 9 seeds fall into one failing family that shows by step 1,000.

## Working agreement: lab notebook shared with Claude on claude.ai

Claude in the claude.ai app ("the reviewer") can read this folder and reviews the work asynchronously. It also keeps the project write-ups.

- **Before starting work in a session, read `REVIEW.md`** (if it exists) and act on open items. Mark them done in `LOG.md`; don't edit `REVIEW.md` yourself.
- **Keep `LOG.md` up to date**, appending a new dated entry after every run or meaningful change:
  - what was run (command, env vars, seeds, steps), and code changes (file + one line why);
  - the numbers (copy the key lines; put long outputs in a `results/` file and link it);
  - anything odd, failed or suspicious, including results that look too good;
  - what you plan next.
- **The log is rotated (owner, 2026-12-07).** `LOG.md` holds the current day only. Earlier days are in `log/<day>.md`, one file per day the entries were added, listed at the top of `LOG.md`. When you write the first entry of a new day, first run `python log/rotate.py` (it moves the finished days, rebuilds the index and checks that no line was lost), then append as usual. When looking up an older entry ("LOG.md 2026-12-01"), look in `log/`. `REVIEW.md` is rotated the same way by the reviewer (`review/rotate.py`): older review entries ("REVIEW 12-05 14:10") are in `review/<day>.md`.
- Keep raw results as files (JSON or text) under `results/` or next to the script, not only in the chat. Never overwrite earlier result files; add a suffix instead.
- Prefer several seeds over one. Say how many runs a claim rests on.
- **Before running:** write the design and predictions as a LOG entry, then compare against them, plainly, when the results are in.
- **Log stamps come from the clock:** run `date` in a separate call before writing an entry. Earlier sessions stamped ahead of the clock.
- **One shared `main` branch:** other sessions push to it. Fetch and merge before pushing; never force-push, rebase or amend. Stage your own files by name, and leave other sessions' untracked files alone unless the owner asks.
- **Plans:** each plan is its own file next to its code, listed in `ROADMAP.md`. Mark a plan's status there when it starts, finishes or is dropped.
