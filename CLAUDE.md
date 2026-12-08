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

## What is here

- `ca/`: Game of Life volumes.
  - `ca.py`: the shared-rule volume (16×16 board × 8 layers, 3×3×3 links, 5 settles, 594 weights) and training/evaluation for Life, HighLife, Day & Night and Seeds.
  - `counter.py`: a "feature school" volume that counts neighbours.
  - `transfer.py`: transplanting features between networks.
  - `volarith.py`: pattern families (still lifes, oscillators, spaceships) and weight-space task arithmetic. Superseded by the spatial version but still used for its pattern generator.
  - `spatial.py` + `sparith.py` + `run_parents.py`: **the current experiment** (below).
  - `mixgrow.py` (pruning and growing when mixing, toolbox), `sweep.py` + `plot_sweep.py` (fine offset sweep), `selectivity.py`, `toolcheck.py`, `summarize*.py`: follow-ups, see LOG.md 2026-12-01.
  - `runs/tied_life_1_None.pt`: the best Life volume.
  - `runs/counter_0.pt`: the neighbour counter.
- `arith/`: long binary addition with a gated, settling 1-D volume.
  - `add.py` (see its docstring and env vars GATE, HARD, NOISE, CURR, STEPS).
  - `runs/tied_two_0.pt`: the one run that learned addition.
  - Load it with `GATE=1`.
- `swarm/`: learning a flock's hidden rule.
  - `sim.py`: the zone flocking model.
  - `learn.py`: the shared per-agent rule net; use env `H=32 POOL=multi MIXL=1`.
  - `pixels.py`: the raw-video volume, which fails.
  - `evalx.py`.
  - `rulex_1.pt`: the best rule net.

## Key findings so far (details in the project docs)

1. **One shared local rule everywhere is the big win.**
   - Life was learned exactly from about 100 example pairs with 594 weights.
   - A per-location volume (152k weights) only blurs the rule; a dense net (526k weights) fails.
   - Shared rules run unchanged on bigger worlds.
2. **Traps:** HighLife (Life plus "born with 6") makes every network learn plain Life and stay there.
3. **Settling must reach a stable resting point.** Long addition (train 8 bits, test 128 bits) worked only with three things together: a learned gate, scoring at two settle counts, and noise on the neurons during training. Even then, 1 of 5 runs.
4. **Flocks:** tracking first, then learning one shared per-agent rule, works. Raw pixels smear and blow up. Pooling neighbours with max+mean (not just sum) and training on mixed densities both mattered.
5. **Feature transplant:**
   - Fine-tuning from another network's weights helps but inherits its traps.
   - Frozen features from a task-specific network are too narrow to reuse.
   - A network trained on a general sub-skill (neighbour counting) plugs into every rule with only a new read-out, and is the only thing that escaped the HighLife trap.

## Current experiment: spatial arithmetic between volumes

The owner's idea is to train volumes on known Life patterns, then mix and match them with arithmetic that uses the volume's spatial structure: neighbourhoods and clusters. **Chosen operations:** cut and paste, cluster set operations, and overlay with an offset.

**Design (`spatial.py`):**
- The board plane is shared (one rule everywhere).
- Specialisation lives along **depth**: 16 layers, each linked only to itself and the layers just above and below.
- Every layer sees the board and feeds the read-out.
- A volume is stored as a list of layers, so volumes can be stacked, overlaid with a depth offset (overlapping layers add), or cut and pasted.
- Edge links that had no partner during training are zeroed at seams.

**Families (from `volarith.py`):**
- `still`: block, beehive, loaf, boat, tub, pond.
- `osc`: blinker, toad, beacon.
- `ship`: glider, LWSS.

Still lifes never show a birth or a death; oscillators and ships do. Mixed family scenes never show dead cells with 6 or 8 live neighbours or live cells with 7 or 8; overcrowding deaths at 4–6 neighbours do occur (counts in LOG.md, 2026-12-01).

**Steps:**
1. `cd ca` then `python run_parents.py`. This trains the parents `still`, `osc`, `ship`, `mixed` (all three) and `soup` (random boards) into `runs/sp_*.pt`, at 2,500 steps each. **Done 2026-11-30 with 3 seeds each (`REPS=3`); see LOG.md.**
2. `REP=r python sparith.py` (r = 0, 1, 2). **Done for all 3 replicates; results and answers are in LOG.md.** It does:
   - parent scores;
   - per-layer ablation profiles and clusters along depth (k-means, k=4);
   - deleting each cluster of the mixed volume (does only one family suffer?);
   - overlays of still+osc, still+ship and osc+ship at offsets 0/2/4/8/12/16, raw and "healed" (retrain only biases and read-out, 300 steps);
   - all three side by side;
   - cut and paste of the most family-specific 4-layer segment into another volume (replace its top 4 layers, or stack on top).

   Results go to `results/sparith_rep<r>.json`; `python summarize.py` pools them into `results/summary.md` and two figures.
3. Then use more seeds per parent (at least 3); single seeds have misled us. Compare against a jointly trained volume (`mixed`). Report whether clusters are contiguous in depth and whether set operations are selective.

**Open questions the owner cares about:**
- Do clusters behave like separable tools?
- Does superposition (offset 0) interfere, while side by side composes?
- Can a mix of family volumes match the full Life rule on random soups?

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
