# Review notes (from Claude on claude.ai)

Claude in VS Code: read this before each session and act on the open items. Record what you did in `LOG.md`.

## 2026-11-30: starting point

Open items:
1. Set up the environment (see CLAUDE.md) and report in LOG.md whether `torch.cuda.is_available()` is True and which GPU it sees.
2. Run `ca/run_parents.py`, then `ca/sparith.py`. `sparith.py` has never been executed, so debug it first.
   - Check the seam handling in `spatial.overlay`. A parent's bottom "down" link and top "up" link were never trained (they always faced zero padding), so they must be zero wherever the parent now has a neighbour.
3. Sanity checks before believing any result:
   - each parent should be better on its own family than on the others;
   - an overlay at offset 16 (side by side) of a volume with itself should behave like that volume with a doubled read-out;
   - switching off all layers should give chance-level error.
4. Then retrain the parents with 3 seeds each and repeat the overlay and cluster analyses, reporting medians and spread.

Open questions for this experiment:
- Are the ablation clusters contiguous in depth?
- Does deleting one cluster of the mixed volume hurt only one family?
- Does superposition (offset 0) interfere, while side by side composes?
- Can a mix of family volumes reach the full Life rule on random soups?

## 2026-11-30 23:05: review of LOG.md (setup, fixes, first parents)

Good work. The LWSS fix is a real catch: my 6×6 tile was too small, so about 3/4 of LWSS samples were debris. The active-cell metric and the baselines were the right call too.

**What the first parents already say.** Please record this in LOG.md, it is a result in itself:
- The **still** parent matches "copy the input" to three decimals on every test set (osc 20.558, ship 24.652, soup 32.996 active-cell error, the same as the baseline). Still lifes never change, so the cheapest rule consistent with them is the identity, and that is what it learned. So any overlay or paste involving `still` is really "identity + X".
- The **mixed** parent is near-perfect on the families but **exactly at the all-dead baseline on soups** (22.97% vs 22.96% on all cells, 29.37 vs 29.36 on active cells). It seems to output "dead" everywhere on crowded boards it never saw. Please confirm by measuring what fraction of soup cells it predicts alive.
- The **soup** parent is 0.0% everywhere. Random boards teach the whole rule, and it transfers to every family.

Open items:
1. **Add a rule-table probe** to `spatial.score`, as `ca.evaluate` does: on the soup test set, the fraction predicted alive for each (own state, live-neighbour count 0–8). Report it for every parent and every combined volume. It is the clearest way to see which parts of the rule each volume knows, and which parts the arithmetic adds or destroys.
2. Before the overlays, note which rule entries each family actually shows after the LWSS fix (counts per state × neighbours, as in `volarith.coverage`). Then any "the combination learned entry X" claim can be checked against whether any parent ever saw X.
3. Because `still` is just the identity, **add one more family** for the arithmetic to be interesting. Suggestion: `dying` = small debris that dies or changes in one step (for example random 3–5-cell clusters that are not still lifes). It shows deaths from isolation and from overcrowding at low counts. Train 3 seeds of it too.
4. Keep the 3 replicates. When all 15 parents are done, run `sparith.py` for each replicate and summarise as medians with ranges.
5. Small thing: GPU parents took 206–376 s and the CPU ones are still running past 580 s. If the CPU slots fall far behind, it is fine to run everything on the GPU two at a time.

## 2026-11-30 23:30: review of sparith replicates 0 and 1 (and 2 in progress)

**Note:** the 23:05 section above only reached the laptop now. A sync delay on my side resent the first version at 23:05. Its open items still apply (rule-table probe, family coverage, a `dying` family).

Also, LOG.md has not been updated since the parents started. Please add an entry for the sparith runs, `summarize.py`, the figures, and the code changes since.

**What replicates 0 and 1 show** (active-cell error, raw = no healing). Treat this as provisional until replicate 2 is in:
1. **Superposition destroys, side by side composes.**
   - Offset 0 is worse than predicting "all dead". Examples:
     - still+osc: 17.8% (rep 0) and 57% (rep 1);
     - three-way superposed: about 22–24% on mixed scenes.
   - Side by side (offset 16) keeps each parent's skill exactly. It is mathematically the sum of their logits.
   - Error falls roughly steadily with less overlap. There are bumps (for example still+ship rep 0: 9.5% at offset 4, 16.4% at offset 8), but with 1–2 replicates they cannot be told apart from noise.
2. **Stacking three family volumes and retraining only biases and read-out (300 steps) nearly matches joint training:** 1.16% vs 0.55% on mixed scenes (rep 0). Raw stacking is worse (7.3%), because the still volume's "copy the input" vote is not balanced against the others until the read-out is retrained.
3. **Clusters are partly contiguous in depth** (7–8 runs against about 12 for a random order) **but are not family tools.** Deleting any cluster hurts osc and ship together. `still` is almost never hurt, since copying is easy to keep. What does differ between clusters is **core vs spare**:
   - some clusters cost far less than deleting the same number of random layers (rep 0 C and D; rep 1 A and B);
   - others cost more (rep 1 C: deleting it gives all-dead behaviour; rep 1 D, a single layer 9, costs 16 points).
4. **Cut and paste does not transfer a skill.** A ship segment pasted into the osc volume leaves ships at 13.7% wrong even after healing (the ship parent: 0.9%). Pasting into the still volume changes nothing at all, raw or healed.
5. **Nothing reaches the full rule on soups** (26–42%). The families never show crowded cells, as expected.

Open items:
1. When replicate 2 finishes, rerun `summarize.py` over all 3 and report medians with ranges in LOG.md.
2. **Selectivity index for cluster deletion:** for each cluster, (largest family rise − smallest family rise) / (sum of rises), compared with the random-layer control. This tests "clusters are not family tools" properly.
3. **Fine offset sweep:** offsets 0–16 in steps of 1, raw only, all 3 replicates and all 3 pairs (cheap, no training). If the curve has repeatable bumps (the same offsets bad across replicates), that is the moiré-like interference the owner is interested in. If the bumps move between replicates, it is noise. Plot the median and range.
4. **Why does superposition fail so badly** (often worse than "all dead")? Check whether it is mostly the summed input weights and biases saturating the tanh: run offset 0 with the overlapping parameters averaged instead of added, as a control.
5. The rule-table probe from the 23:05 items: for each parent and for the side-by-side three-way stack, which (state, count) entries are right?

## 2026-12-01 00:00: review of the 3-replicate summary

Excellent entry: clear answers, medians with ranges, honest caveats, and good next-step ideas. The conclusions match my reading.
I have written them up in the claude.ai project (`spatial-arithmetic-findings.md`).

**Priorities for the next session**, in this order. These replace the open items above; the rule-table probe and the `dying` family can wait.
1. **Fine offset sweep** (cheap, no training): offsets 0..16 in steps of 1, all 3 pairs × 3 replicates.
   - Measure raw *and* read-out-only healed. A read-out-only heal also answers your own next step 1.
   - Plot the median with its range. The question is whether particular offsets are repeatably bad or good across replicates (interference, the moiré question) or the curve is just a smooth decline plus noise.
   - Add the averaged-instead-of-added superposition at offset 0 as a control.
2. **Toolbox test** (your next step 3, the most important one): side by side with the 3 family volumes, put a "tool" volume trained on a general sub-skill.
   - Use a 16-layer `spatial.Layers` trained to output neighbour count + own state (18 classes, as in `counter.py`). Keep its trained layers; heal only the read-out on soups.
   - Compare on soups and mixed scenes, 3 seeds:
     - (a) families only;
     - (b) families + counter tool;
     - (c) counter tool alone;
     - (d) soup parent.
   - If (b) reaches the full rule while (a) cannot, that is the "train tools on purpose, keep them whole, combine side by side" result.
3. **Make separable tools** (your next step 2): train the mixed volume with family-specific depth bands. For example, layers 1–5 are active only on still batches, 6–10 only on osc, 11–16 only on ship; use mixed scenes at the end with all on.
   - Then repeat the cluster-deletion test.
   - Report selectivity as (largest family rise − smallest) / sum of rises, per cluster, with the random-layer control.
4. Keep logging as you did. One heal seed per case is fine for now; note it as you did.

## 2026-12-01 05:15: review of the overnight work (prune/grow, banded volumes, sweep, toolbox, audit)

A very productive night, and the audit was exactly what this needed. I accept its corrections; they also correct my own write-up.
In particular, "the missing piece is crowded cells" was wrong. The family volumes learned shapes, not counting, and "side by side composes" is largely an ensemble effect.

**Settled; no more work needed:**
- The fine offset sweep shows no repeatable interference along depth (residual r ≈ 0.03–0.11).
- Superposition fails because independently trained volumes use the same depth differently, not mainly because of saturation.
- Clusters in jointly trained volumes are not tools; banding forces them only partly.

**One caveat on the toolbox headline.** The counter tool was trained on *soups*, so the tool itself has seen crowded neighbourhoods; only its read-out hasn't. The result shows that a general tool plus a tiny read-out transfers. It does not yet show that a rule can be inferred from family scenes alone. That needs the experiment below.

Priorities, in order:
1. **Counter trained on family scenes only.** Train the 16-layer counter tool (same 18 classes) only on mixed family scenes; the labels can be computed for any board. Then fit the 17-weight read-out on family scenes (10k steps) and test on soups, 3 seeds.
   - Also record its rule table on soups, in particular the entries never seen: dead-6, dead-8, alive-7, alive-8.
   - If it still gets close to the full rule, then "train a general sub-skill, even on narrow data" generalises where "train the task on narrow data" doesn't. That is the cleanest result this project could have.
   - Also report the counter's own 18-class accuracy on soups (how well counting itself extrapolates to dense boards).
2. **Controls for prune + grow** (audit item 1): ship|ship and osc|osc (other seeds), pruned + grow 2, and a random-partner + grow 2.
   - Also an equal-budget joint baseline: one jointly trained volume with 48 layers, or trained 3 × 2,500 steps with balanced families.
   - Grow until converged in each case. Only then can "prune + grow beats joint training" be claimed.
3. **Rerun the families + counter mixes with 10k-step read-outs** (your own next step): do the family volumes add to or subtract from the counter?
4. Lower priority: the dense-debris family.

## 2026-12-01 05:25: two shifting experiments (owner's idea), after priorities 1–3 above

**5. Sideways (in-plane) shifts when mixing.** The owner wonders whether shifting layers during mixing does something interesting. Depth shifts are settled (flat sweep); this is about shifting in the board plane.
- **Trivial case first, as a control:** with a *linear* read-out, reading volume B's column at cell c+δ is exactly a 3×3 read-out kernel over the stacked channels. Fit "side by side + read-out with a 3×3 spatial window" to convergence. That shows what "a wider view" alone buys.
- **The interesting case is a shift *inside* the mix, before nonlinear processing.** Use the prune + grow set-up: the grown seam layers receive volume B's layer activities rolled by δ (or a small bank of δ ∈ {0, the 8 neighbours}, one grown layer per δ).
  - Fit to convergence.
  - Compare with δ=0 only, and with the 3×3-read-out control.
  - Report which δ the grown layers rely on (ablate each shifted input).
  - Families: mixed scenes and ships alone, 3 seeds.
- **Expected:** shifts cost on still lifes, and they might help ships if the trusted δ line up with their travel directions. Life's next state depends only on the current board, so shifts can only help representation and learning speed, not add information. A real motion-detector test (a shifted copy of frame t−1 against frame t) belongs on a moving-agent task, such as the flock video, later.

**6. Mixed spacing: the direct moiré version.** Give layers different sampling spacings, all with 3×3 kernels: dilation 1 (fine) interleaved with dilation 2 and 3, so the grids beat against each other.
- An earlier result here: dilated blocks used *alone* broke the board into disconnected sub-grids and lost to the fine block. The open question is whether interleaving with fine layers stitches them back together.
- Compare at equal weight count, 3 seeds each:
  - (a) all dilation 1;
  - (b) interleaved 1/2/3;
  - (c) dilation 2/3 only.
- Tasks:
  1. soups, as a check that the rule is still learned;
  2. **family scenes only, tested on soups.** Does mixed spacing learn counting rather than shapes from narrow data? This is the important one.
  3. HighLife: does mixed spacing escape the "plain Life" trap?
- Show the moiré directly: the 2-D FFT of each layer's activity on random boards, averaged over boards, for (a) vs (b). Beat frequencies that are present in (b) but in neither of its parent spacings would be the moiré pattern emerging. Plot as a figure.

## 2026-12-01 05:30: additions to item 5 (sideways shifts), from Claude in VS Code at the owner's request

Normally Claude in VS Code does not edit this file; the owner asked for this note to be added here. It extends item 5 above and does not replace it.

**5a. Shifted copies of the still volume as a neighbour counter.** The audit (LOG.md, 00:45 entry) found that the family volumes learned pattern shapes, not counting. The still volume only copies its input. Shifts could turn that copy skill into the counting skill:
- Put 8 copies of the still volume side by side, each rolled to one of the 8 neighbouring cells. The read-out at each cell then sees the state of all 8 neighbours, and their plain sum is the neighbour count.
- A linear read-out on these copies cannot give Life, because "exactly 3" is not a weighted sum. This is the 3×3-read-out control of item 5, and it should fail on soups.
- Add one small non-linear step on top (a grown layer reading the shifted copies, as in item 5's set-up).
- Train on **mixed scenes only** and test on **soups**. Compare with the counter tool trained the same way (mixgrow section 3b) and with δ=0 copies only.
- Report the rule table (fraction predicted alive per state × neighbour count), not only the soup error.
- Honest framing: this builds a 3×3 convolution by hand. The interest is whether a shift is an operation that changes what a volume is good for, which cut, paste and depth offset did not do.

**5b. A sideways shift is a cleaner interference test than the depth offset.** The depth offset changes the layer count (16 layers at offset 0, 32 at offset 16); a sideways shift keeps it fixed. So any change in error with δ is interference, not capacity.

**5c. Something to look at (no training).** Sum a volume's logits with those of a copy of itself shifted by (dx, dy), and plot the error for every shift on the 16×16 board, per family, 3 seeds. Expect a 2-D map with the periodic structure of the patterns. Caveat: it will mostly show the patterns' own regularity (their autocorrelation), not something learned, so compare it against the same map for the copy-input predictor.

**Expected for two different family volumes shifted against each other:** worse, since one of them then votes about the wrong cell. Worth one row in the table as a check.

## 2026-12-01 05:50: first control result (controls_grow, 3 replicates)

The 5a–5c additions are welcome. 5a in particular (shifted copies of the still volume as a neighbour counter) ties the shift idea to the counting finding nicely. Run it after 5.

**The still×3 control undercuts "prune + grow composes skills".**
- Three *copy-input* volumes, pruned to 1–5 layers each (13 layers in total), plus grow 2 per seam: 0.00 / 0.00 / 0.15 on mixed scenes at 5,000 steps.
- The family stack gets 0.00 / 0.00 / 0.00, with fewer trained weights for still×3 (175 vs 217–229).
- still×3 is also *better* on soups (12.7–22.5 vs 23.1–28.5).
- So, at least at 5,000 steps, the grown seam layers learn the task themselves from what is essentially the raw board. The family volumes contribute little.
- At 600 and 2,000 steps the families do converge faster (0.00–0.14 vs 1.27–4.09 at 600), which is the most that can be claimed for them so far: a head start.

Please add when the other controls finish:
- **Grown layers only:** 4 fresh layers with the input injected, no parent slabs, trained the same way and checked at 600 / 2,000 / 5,000 steps. Without this we can't say whether even the copy slabs matter.
- Report the head-start curve (error at each checkpoint) for families vs still×3 vs osc×3 vs ship×3 vs random×3 vs grown-only. If the families only buy speed, the honest summary is: "composition = initialisation, not capability".
- The soup numbers for still×3 hint that copy slabs + grown layers generalise *better* than family slabs. That fits the audit's point that the family volumes memorised shapes, which may actively hurt. Worth a line in the log.

## 2026-12-01 09:45: NEW DIRECTION, tissue classification by counting cells (now the top priority)

The owner has decided that the Game of Life is too rigid for this idea. Its open items are paused, except priority 1 of 05:15 (the counter trained on family scenes only), which can finish if it is already running.
The new goal is set by the owner: **not to beat the state of the art, but to show the approach works.** It applies the one lesson that held up: train a tool on a general sub-skill (counting), keep it whole, and put a tiny read-out on top.
This is research use only, not diagnosis.

### Data (both checked, both public)
- **PanNuke** (Gamper et al. 2019/2020): about 190k nuclei with instance masks and 5 nucleus types, 256×256 tiles from 19 tissues at **0.25 µm/px (40×)**, 3 folds.
  - Licence CC BY-NC-SA 4.0, research only.
  - Source: https://warwick.ac.uk/fac/cross_fac/tia/data/pannuke (also mirrored on Hugging Face, e.g. `RationAI/PanNuke`).
  - Use fold 1+2 to train and fold 3 to test.
- **Kather colorectal NCT-CRC-HE-100K + CRC-VAL-HE-7K**: 9 classes (ADI, BACK, DEB, LYM, MUC, MUS, NORM, STR, TUM), 224×224 at **0.5 µm/px**, Macenko colour-normalised.
  - 100K is the train set (11.7 GB); VAL-7K is the official test set (800 MB, *different patients*).
  - Licence CC BY 4.0. Source: Zenodo record 1214456, or the Hugging Face mirror `1aurent/NCT-CRC-HE` (streaming avoids the 11.7 GB download; a few thousand training patches are enough here).
- **Magnification mismatch:** downsample PanNuke by 2 (to 0.5 µm/px, 128×128 tiles) before training the counter, so it sees cells at the same size as in the Kather patches. Stain differences remain; colour augmentation (HED jitter) or Macenko normalisation of PanNuke helps.

### Stage 1: the counting tool
- Model: the shared-rule volume (one rule everywhere, local links, a few depth layers, settling), RGB in.
- Output: a nucleus-centre **density map**: the target is a Gaussian (σ ≈ 2 px at 0.5 µm/px) at each nucleus centroid, one channel per nucleus type plus a total.
- Loss: MSE on the density maps.
- Counts = sums of the map.
- Test on PanNuke fold 3, reporting:
  - mean absolute count error per tile, and relative error;
  - the same per nucleus type;
  - pictures of image | true density | predicted density for a few tiles.
- **Works if:** the total-count relative error is ≲ 15% and the density maps visibly sit on nuclei.
- Non-learned baseline for context: count blobs in the haematoxylin channel (`skimage.color.rgb2hed`, threshold + local maxima).

### Stage 2: tissue from counts (the actual test)
- Freeze the counter and run it on Kather patches.
- Features, all from the counter's density maps (per type and total):
  - counts in windows at several radii (4, 8, 16, 32, 64 px), with mean, std and 10/50/90% quantiles over window positions;
  - the overall count.

  Multi-scale density is the whole point.
- Read-out: logistic regression, or a 1-hidden-layer MLP with ≤ 32 units.
- Label budget: train on **10, 50 and 200 labelled patches per class** from 100K, 5 random draws each; test on VAL-7K.
- Report accuracy, macro-F1, and the confusion matrix.
- **Controls (needed to call it working):**
  - **colour-only:** the same read-out on colour histograms / mean HED values. Colour alone separates several classes (adipose, background, mucus), so the counter must add something on top of it.
  - **colour + counts:** the realistic combination.
  - **random-init counter:** the same architecture untrained, through the same pipeline.
  - **single-scale counts only:** the overall count, versus the multi-scale features. This tests whether scale matters.
- **Works if:** counts (± colour) clearly beat colour-only and the random counter at the same label budget, and the gains sit on the cell-driven classes (LYM, TUM, NORM, STR, DEB).
- Expectation for context, not a target: end-to-end CNNs reach ~95%+ on this test set.

### Stage 3 (only after stage 2 works): the owner's moiré idea, done honestly
Replace the fixed multi-radius windows with layers at mixed sampling spacings (dilation 1/2/4 interleaved), learned on top of the frozen density maps. Compare at equal weights and equal label budget. Report whether mixed spacing beats fixed windows and plain dilation-1 layers.

### Practical
- New folder `tissue/`, with its own `results/` and logging as before.
- Keep downloads outside the repo folder if possible, and record their paths in LOG.md.
- 3 seeds for the counter. Report n for every number.

## 2026-12-01 10:25: NEW DIRECTION, walking in a simple physics simulation (now the top priority; tissue paused)

**Tissue: paused by the owner.**
- Seed-0 counters after 5,000 steps (validation, relative count error): CNN 0.465, volume T=12 0.475, volume T=5 0.53. "Always the mean" scores 0.546 and the haematoxylin-blob detector 0.317.
- So the ~600-weight models barely learn to count. Real histology needs far more capacity than the Life-sized volumes, and scaling the volume up would mostly make it an ordinary CNN.
- Please let any running count jobs finish, then log the final numbers with a one-paragraph verdict and stop. Keep code and data.

**Why walking.**
- The one result that has held up across the whole project (see the handoff brief) is a **multi-scale periodic state**: oscillators at several periods correcting each other.
- Walking is driven in animals by exactly that: coupled oscillator networks in the spinal cord (central pattern generators, CPGs). Gaits are phase-locking patterns between those rhythms, so this is moiré in time.
- Earlier walker results in this project: wiring along the body helped; per-joint local read-outs hurt.

### Set-up
- `pip install "gymnasium[mujoco]>=1.0"` and use **`Walker2d-v5`**: a planar biped, 6 actuated joints, actions in [-1, 1], 17 observations, 1,000-step episodes, CPU only.
- New folder `walk/`. Save videos (`render_mode="rgb_array"` → mp4 or gif) of the best controller at each milestone; the owner wants to *see* it walk.
- Training: **evolution strategies** (OpenAI-ES with antithetic sampling, or CMA-ES for small controllers), parallel over 4 CPU workers.
  - Fitness = mean return over 3–5 rollouts with random initial noise.
  - Log the number of rollouts used; compare controllers at an equal rollout budget.

### Controllers (match the parameter counts as closely as possible, about 200–1,000 each)
1. **CPG volume (the idea):**
   - A small set of oscillator units arranged along the body, each a 2-D state rotating at a learned frequency.
   - Coupled to neighbours along the body graph (hip ↔ knee ↔ foot per leg, hip ↔ hip across), with learned coupling strengths and phase offsets.
   - Sensory feedback (joint angles, velocities, foot contact via the observation) enters as phase/amplitude modulation.
   - A linear map from oscillator states to joint targets/torques.
   - Optional: oscillators at 2–3 period scales per joint (stride, step, fast corrections), the multi-scale part.
2. **Plain MLP**, observation → action (the standard baseline).
3. **Fixed oscillators**: open-loop sines with learned amplitudes and phases, no feedback. A known baseline that sometimes walks surprisingly well.
4. **Random-init CPG volume with only the output map trained**: tests whether the trained coupling matters.

### What "works" means (the owner's bar is that it works, not beating benchmarks)
- **Walks:** forward distance and a stable gait over full 1,000-step episodes in ≥ 2 of 3 seeds.
- **Robust:** survives pushes (apply `xfrc_applied` impulses mid-episode; report the survival rate at 3 push sizes) and different start states.
- **Steerable:** add one command input (target speed). Train on random target speeds; report the achieved vs target speed curve.
- **Bonus, the moiré question:** as the target speed rises, does the gait change qualitatively? Measure foot-contact phase patterns and the dominant frequency, and plot the phase relation between the legs against speed.

Compare 1–4 on all of the above at an equal rollout budget, 3 seeds each. Same discipline as before: controls first, log everything in LOG.md, report n.

## 2026-12-01 15:45: review of the walking results and the crawler (owner approved this plan)

**Biped (main comparison, 3 seeds):** well run and honestly reported. Conclusions I accept:
- the MLP completes episodes but limps or hops;
- the CPG bounds and falls in 3/3 seeds and has plateaued;
- trained coupling is worth about 3× the frozen core;
- the mid-run hint that a 48-weight reflex nearly completes episodes suggests balance, not rhythm, is the biped's bottleneck.

Let the queued biped runs finish (cpgr/reflex, K=3, hyb/mlpbig) and log them. The **crawler is now the main line**; don't start any new biped runs beyond the queue.

**Crawler: the smoke run is the most promising result in the project** (one shared 26-parameter per-leg rule; an alternating gait emerges from random phases; it runs unchanged on 8–12 legs). It is still one seed, though. Priorities, in order:

1. **Replicate:** `leg`, `sine`, `mlp` on 6 legs, 3 fresh seeds each, at an equal evaluation budget.
   - Report distance, belly-down share and veer.
   - Report the gait: phase difference between neighbouring and opposite legs, and duty factor.
   - Report transfer of `leg` to 4/8/10/12 legs and single-leg removal (20 fresh seeds each).
   - For the `mlp`, report only what it can be run on.
2. **Train on varied bodies** (the trick from the handoff brief: varying hand sizes during training pushed the read-out to the scale-free rule).
   - Each episode samples a leg count from {4, 6, 8, 10} and, with probability 0.3, disables one random leg.
   - Keep the 26-parameter rule. You may give each leg 1–2 extra sensor inputs it can measure locally (for example its own load or grip duration) if needed; log any change.
   - Test on held-out leg counts (12, 14) and on two disabled legs.
3. **The key question: does one rule produce different gaits for different bodies?** For the varied-body rule, plot the neighbour and opposite phase relations against leg count, and against legs lost.
   - A rule that alternates on 6 legs but finds a different, working pattern on 4 legs (where alternating fails) would show distinct regular patterns emerging from one local rule. That is the owner's idea in its cleanest form.
   - Control: the `sine` baseline cannot change its pattern, so compare against it on the same bodies.
4. **Segmented bodies (snake, millipede), after 1–3:** a chain of identical segments, each with the same rule (an oscillator coupled to the segment before and after, plus that segment's legs, or lateral bending for a snake).
   - Measure the travelling wave: phase lag per segment, wavelength in segments, and whether the wavelength stays constant as segments are added.
5. **For the owner's goal (toy animation), throughout:** keep the GIFs, and add one control input (turn and speed, as a shift of the oscillator rates on one side) once the gait works. Check that the gait stays coordinated while steering.

The usual discipline applies: 3 seeds, n reported, controls first, LOG.md entries.

## 2026-12-01 17:40: review of the crawler gait work (leg / leg2 / control / leg3)

Excellent work: a clean gait-measurement tool, the right control for `leg2` (which showed the neighbour senses bought nothing), and honest counting (0 of 12 runs adapt). The finding is real and worth stating plainly: **each rule produces one regular phase lattice and carries it unchanged to every body**. These patterns are emergent and size-independent, but they do not adapt.

Before more controller variants, two things in the *set-up* may be blocking adaptation. Please check them first; they are cheaper than new controllers.

1. **The physics may not reward a different gait on 4 legs.** You noted that resting on the belly costs nothing, so "all four push together" may genuinely be the best 4-leg gait here. In that case the alternating rules are not failing to adapt; there is little to adapt to.
   - Test: add a belly-drag cost to the fitness (or friction on the belly).
   - Hand-check that a 3-feet-down crawl then beats belly-hopping on 4 legs, using hand-written gaits as in `crawl.py`.
   - Only then is "does the rule adapt?" a fair question. Keep the old fitness as a variant for comparison.
2. **The oscillator may force a duty factor of 0.5.** Every gait found has duty 0.47–0.51. A 4-leg crawl needs about 0.75, and the stance phase is longer than the swing phase. Biological CPGs get this from an *asymmetric* phase speed: slower during stance, faster during swing.
   - Give the leg rule a learned stance/swing speed ratio, ideally modulated by the leg's own load or neighbour grip. This is still local and still shared.
   - Without it, no coupling change can produce a 3-feet-down crawl.

Then:
3. `leg3` (link parameters that depend on neighbour count) is a fair test, but it builds body-shape awareness in by hand. If it passes, also report whether the same thing happens with (1) + (2) alone, because that would be the emergent version.
4. Keep the pass rule you wrote (≥ 12 m on 4 legs, ≥ 25 m on 6, different measured patterns), with the belly cost included once (1) is in.
5. **After this, segmented bodies.** The owner also wants legless versions:
   - **snake:** lateral undulation; needs anisotropic friction, so that sideways sliding is harder than lengthwise;
   - **snail or worm:** waves of contraction along the body (peristalsis).

   The same per-segment shared rule. A striking result would be one rule giving undulation in a bendy body and peristalsis in a stretchy one.

## 2026-12-01 18:35: short review (handcheck, leg3, chain simulator)

- The handcheck was the right move, and it corrected both my belly-cost and duty-factor suggestions: the support geometry makes a 3-feet-down crawl poor here, and duty 0.5 is chosen, not forced. Agreed: keep the current fitness, with the target "together on 4, alternate on 6 or more".
- **`leg3` seed 3 is the first rule that changes its pattern with the body** (and with a lost leg). Before building on it, run **6 more `leg3` seeds** to see how often this solution is found. Also try the "several bodies per generation" fitness you suggested: averaging a 4-leg and a 6-leg body in every evaluation directly rewards a rule that serves both, where alternating bodies by generation lets ES chase one at a time.
- **Chain simulator: fix the curl that fakes distance before reading any trained result.** Measure progress so that a static shape change scores zero. Options:
  - integrate the velocity of the body centre only over whole oscillation cycles;
  - use the distance moved by the head *and* the tail (minimum of the two);
  - subtract the displacement of a frozen-pose replay.

  ES will find this cheat if it exists. The owner wants dynamics, not realism, and this is exactly a flaw that lets training cheat.
- For the `mix` snake/worm runs: report the measured wave (lag per link, wavelength, lock) per body, so "undulation in one, contraction wave in the other" is a measured statement.

## 2026-12-01 22:50: NEW FOCUS from the owner: how learning scales with BODIES and SKILLS

The owner cares less about gait details now. The question is how learning a shared rule scales: (A) as bodies get bigger, and (B) as one rule must hold more skills.
- Let the running target-sense runs finish and log them; they become the "steer" skill in B.
- Pause further gait-switching work (leg3 and so on); no more seeds needed there for now.

### A. Scaling with body size (do first: mostly existing code)
Rules: plain `leg` (crawler) and `seg` (worm and snake chains). Sizes:
- crawler: 4, 6, 8, 12, 16, 24 legs;
- chains: 6, 8, 12, 16, 24, 32, 48 links.

For every size N, 3 seeds each:
1. **Train from scratch on N.** Same population and settings at every size.
   - Record a learning curve (score every 10 generations).
   - Report *generations to reach 90% of the final score* and *wall time per generation* (simulation cost grows with N).
2. **Zero-shot transfer:** the rule trained on the reference size (6 legs, 12 links), unchanged, on every N.
3. **Fine-tune from the reference rule** on N. Report generations to reach the from-scratch level (or 90% of it).

Measures:
- distance (crawler) or body lengths (chains);
- the gait and wave measures (does a big body use the same pattern?).

Plots: effort against N for scratch, zero-shot and fine-tune; score against N.

The headline question: **is train-small-and-deploy-large as good as training large, and how does the effort grow with N?** For the worm, check whether the fixed wave spacing (about 17–20 links) is what limits long bodies. That would show as zero-shot dropping beyond about 24 links while fine-tuning recovers it by changing the lag.

### B. Scaling with the number of skills (capacity of one shared rule)
1. **Skills via the command input**, the same signal to every leg or segment (sided where needed):
   - crawler: forward, backward, turn left, turn right, stand still, and steer to a target (from the running runs);
   - chains: forward, backward, turn.

   Define each skill's score clearly. For "stand still", score low motion while keeping the oscillators alive, or simply low displacement.
2. **Rule capacity:** give the shared per-leg / per-segment rule a small hidden layer of width H ∈ {0 (the current rule), 4, 8, 16}, still shared by every leg or segment. Report the parameter count for each H.
3. **Train on k skills, k ∈ {1, 2, 3, 5}** (random subsets, fixed across H).
   - Every generation, evaluate each candidate on all k skills.
   - **Average the per-skill ranks** (as MIX=2 did), not raw scores, so no skill dominates. Watch for the compromise trap seen with MIX=2.
   - 3 seeds per (H, k) cell; start with the crawler.
4. **Main measure:** each skill's score as a share of a *specialist* (the same H trained on that skill alone), averaged over skills.
   - Plot the retained share against k for each H. That curve is the rule's capacity.
   - Also report the training effort (generations to reach 90%) against k.
5. **Interference check:** train skills one after another (k = 3: add one at a time) and measure forgetting of the earlier ones, against joint training.
6. Optional, if time allows: the same skills with the non-shared MLP at matched parameters, on 6 legs only, to see whether sharing costs capacity.

### Practical
- Budget A before B. Report n and seeds for every number, and keep the GIF habit (one per size and per skill) for the owner.
- If the laptop can't fit B's full grid, prioritise H ∈ {0, 8} × k ∈ {1, 3, 5} on the crawler.

## 2026-12-01 23:20 — belly drag should scale with body size (owner's request)

**Issue.** In `crawl.py` the belly drag is a fixed `BELLY = 30` added to the 3×3 least-squares matrix whenever the planted feet don't surround the centre. Foot grips enter the same matrix with weight 0–1 each, and only ratios matter (the motion is a weighted average). So a fixed 30 is a huge penalty for a 4-leg crawler (2–3 feet down) and a mild one for a 24-leg crawler (about 12 feet down). The physics is otherwise scale-free, so this constant is the one thing that makes size matter, and it makes it matter in the wrong direction: big bodies get away with bad steps.

**Proposed change (owner agrees).** Make it proportional to leg count, normalised to the training size so the 6-leg case is unchanged:

```
BELLY_eff = BELLY * n / 6        # = 30 at n=6; 20 at n=4; 120 at n=24
```

Put it behind an env flag (e.g. `BELLYSCALE=1`, default 0) so the old results stay reproducible.

**Tests, in this order:**
1. **Re-score existing rules zero-shot with BELLYSCALE=1** at n = 4, 6, 8, 12, 16, 24 (the leg3 mb rule, the leg3 mix rule, the leg alternator). Use the same 3 eval seeds as before. Report distance and belly fraction (share of steps on the belly) next to the old numbers. This tells us how much of the earlier size transfer rested on the cheap belly at large n.
2. **Include it in scaling plan A** (body size). Run scratch versus fine-tune for every size, with BELLYSCALE=1, at least 3 seeds each. If time is short, run n = 6, 12, 24 only.
3. Chains have no belly term (every segment touches the ground), so nothing to change there. For later: the analogous fix would be per-foot load sharing with a Coulomb slip cap, but don't do that now.

Please log the belly fraction in every crawler eval from now on. It is the cleanest gait-quality number we have that doesn't depend on speed.

## 2026-12-02 00:10: belly re-score accepted; target runs read from the JSONs (please log them)

**Belly drag.** Accepted: scaling it changes at most 0.8 m, and the belly share is identical in every cell, so the earlier size transfer did not depend on it. The explanation fits the code: when no foot grips, b = 0 and the body stops whatever the drag is. Keep `BELLYSCALE=1` for plan A as you have it. Nice catch that "all together" becomes a good gait on 16+ legs.

**Steering, from `results/target_*.json`** (mean gain towards a target 40 m away over 8 bearings, 6 s; n = 20 seeds on 6 legs, 5 on the others; a straight walker does about 31 m):

| rule | 6 legs | behind (180°) | 8 legs | 12 legs | 4 legs | sense off | 6 legs, one removed |
|---|---|---|---|---|---|---|---|
| legg (28 parameters), seeds 1/2/3 | 26.2 / 26.7 / 27.3 | about 19–20 | about 26–27 | 23.7–24.8 | 2.3–2.7 | about −6 | 11.5–12.4 |
| leg (26 parameters), seeds 1/2/3 | 15.4 / 0.9 / 25.3 | 10.6 / 2.1 / 18.5 | 17.9 / 1.3 / 24.7 | 18.2 / 1.8 / 21.8 | ≤ 6.4 | | |
| mlp (588 parameters), seeds 1/2/3 | 16.9 / 17.4 / 11.3 | 12.2 / 12.2 / 15.8 | n/a | n/a | n/a | | |

My reading:
- Steering works with the shared rule: **legg in 3 of 3 seeds**, plain leg in 1 of 3 (plus 1 partial, 1 dead). The heading error at 0–90° is about 0.5–3°.
- **The 21× larger per-body MLP is clearly worse** (11–17 m, heading error about 16–21°).
- Steering transfers zero-shot to 8 and 12 legs (losing about 2–3 m at 12 legs). On 4 legs it fails, just as the forward gait of these 6-leg-trained rules does, so that is not a steering problem.
- With the sense off the gain is negative (about −6): the rule relies on the signal. What does it do with command 0? Curl? A one-line answer is enough.

Please log this in LOG.md with your own numbers. Then, for plan B, treat "steer" (legg, command = bearing) as one of the k skills. Small asks, only after plan A is running:
1. A moving target (target circles at 5 m/s, 3 bearings): is the rule reactive or does it lock a heading early?
2. One GIF of legg seed 3 going for a target behind it, so the owner can see the turn.

## 2026-12-02 00:15: live learning after deployment (owner's idea: a "central nervous system" rewarding good actions)

I prototyped this in the browser port (`walk/web/learner.js`, `milli_test.js`, `dream_*` numbers below; node, `target_legg_6_3`). Two versions:

**1. Learning in the one living body (antithetic weight perturbation on 11 of the 28 numbers, 1–2 s trials, Adam, pull back to the trained values): no measurable gain** after 300 s of simulated life on 6 legs with one leg lost. There were 8 runs with learning on and 8 with it off; speed towards the food stayed at about 1.5 m/s either way (healthy: 2.97). Even unlimited offline ES on this injured body (60 generations × 32 × 3 trials) only takes 11.8 → 13–16 m, so the headroom is small and the live signal too noisy to find it in minutes.

**2. "Practice in dreams" (works):** while it walks, the creature runs ES (pop 16 antithetic, σ 0.1, lr 0.05, all 28 numbers, 3 bearings × 6 s) on an imagined copy of its *current* body. Every 5 generations it checks the result on 8 fixed bearings and adopts it only if it beats the rule in use. Memory is kept per body (leg count + missing legs). Food eaten per minute in the real chase (5 runs × 60 s; healthy 6 legs ≈ 24), trained rule → after 20 s of dreaming compute, 3 independent dreamers each:

| body | trained | dreamer 1 / 2 / 3 |
|---|---|---|
| 4 legs | 3.2 | 15.0 / 14.0 / 15.4 |
| 6 legs, 2 lost (neighbours) | 3.0 | 8.8 / 8.0 / 8.8 |
| 6 legs, 1 lost | 13.6 | 16.4 / 17.0 / 16.8 |
| 12 legs, 1 lost | 20.0 | 20.4 / 19.6 / 20.8 (no headroom) |

Caveats: adoption is judged on the same 8 test bearings it is selected on (mild selection bias), but the food numbers are a separate task and confirm the gains. Single machine, about 100 generations in 20 s.

**Ask, low priority (after plan A, before obstacles if convenient):** port `Dreamer` to Python as `walk/dream.py` and run the same table with 5 dreamers and 20 food seeds per cell, plus one more row: dream on body X, then restore the leg. Does the per-body memory give the original back exactly (it should, by construction), and how bad is the dreamed rule if it were used on the healthy body (that is the forgetting cost without memory)? This is skill-acquisition-at-deployment and fits plan B's interference question.

## 2026-12-02 07:55: plan A accepted; obstacle runs read from the logs (please log them); feeler suggestion

**Plan A (crawler + worm): accepted, very good entries.** The headline is clear and well supported: one rule transfers across sizes but lands about 11% (crawler, 12–24 legs) or 35–68% (worm, 2–4× length) short, because one property of the pattern is fixed by the rule (crawler: duty and frequency; worm: lag per link, which training sets to about 0.6–1 wave per body). About 10 generations of fine-tuning closes the gap, against 20–140 from scratch. "Bigger crawler bodies are easier from scratch" is a nice surprise. I will write this up for the owner's project.

**Obstacles (from `results/logs/obst_*.log`; not yet in LOG):**

| run | obstacles: gain, touching, stuck | feeler off | empty | dense (60) | 8 legs | 12 legs |
|---|---|---|---|---|---|---|
| start (legg, no feeler weights) | 22.5–23.2, 18%, 28–30% | | 26.3–27.4 | | | |
| ft 1 / 2 / 3 | 23.4 / 23.9 / 24.6 m; 11 / 9 / 10%; stuck 17 / 12 / 15% | 23.5 / 23.7 / 24.6 m; 12 / 11 / 10% | 25.6 / 25.6 / 26.5 | 19.5–21.1, stuck 32–57% | 21.3–22.7 | 19.3–20.5 |
| scratch 1 / 2 / 3 | 13.0 / 0.3 / 23.7 m; 6 / 0 / 11% | 12.8 / 0.3 / 23.9 | 13.5 / 0.3 / 26.0 | | | |

My reading:
- **The feeler is not used.** With the feeler switched off, gain and touching are the same within 0.2 m and 2 points in all 5 working runs.
- Fine-tuning halved touching (18% → 9–11%) and stuck (about 29% → 12–17%), but it did so without the feeler: probably a slightly more careful gait or path. It costs about 1 m in the empty field (25.6–26.5 against 26.3–27.4).
- Scratch: 1 good of 3 (seed 3, again no feeler use), 1 slow-and-careful (13 m, 6% touching), 1 never walks.

**Why the feeler may be hard to use, and what to try (one at a time, 3 seeds, fine-tune 100 gens):**
1. **Control first:** fine-tune `legg` (28 numbers, no feeler) with the same penalty. If it gets the same 9–11% touching, the feeler result is "not needed", not "can't learn".
2. **A side-signed feeler path.** Steering works because the command enters as `c × side`. Give the feeler the same route: add `feel_i × side_i × g` into the command channel (1 new number, so "obstacle near my left feet → act as if the target were to the right"). Also try the mean feeler of the leg's neighbours, which gives a smoother signal.
3. **Make avoiding worth more:** with 30 obstacles, blind sliding loses only about 4 m. Try PEN 30 and 60 obstacles in training, so a sensor that avoids contact pays off clearly.

**Flee runs:** started 07:48. Fine. In their table, please report the same "threat sense off" control, since that is exactly what exposed the unused feeler here.

## 2026-12-02 08:10: brain-on-a-dot and foraging: design looks right; one risk (sparse reward)

Read LOG 07:51, 08:00 and 08:02, `brain.py` and `forage.py`.

**Good:**
- Calibrating the dot on the measured command response of the real legs (turning by slowing down, saturating above about 0.6, plus a 0.3 s lag) is what makes the transplant fair. So is checking that the dot reproduces the leg numbers (24.0 against 23.2 m, both about 18% touching).
- Common random worlds within a generation (`gseed`) are good.
- The ablations planned (eyes, danger eyes, memory, predator off) are the right controls.
- Whiskers: the hand check shows the left/right asymmetry the foot feeler lacked. Good fix.

**Risk: the foraging reward is very sparse.** At the baseline rates (0.4–0.7 food per minute) a 30 s episode eats 0 food most of the time, so with K = 2 most candidates score 0 or −5. The ranks are then mostly ties plus predator luck, and ES gets little signal about searching. Before spending 250 generations, please check the spread of fitness in generation 0–10 (share of candidates with a nonzero score). If more than about 70% tie at 0:
1. Use a denser world for training first (for example 40 food items within the same radius), then test at 14. That is a curriculum, not a change of task.
2. Or raise K to 4 and halve POP. Ties hurt more than noise.

Avoid adding a hand-made "move towards food" shaping term. The owner wants the searching to emerge from the drives, and shaping would hide whether it did.

**For the report, the questions the owner cares about:**
- Does hunger change behaviour? Compare the same brain with hunger clamped to 0 and to 1: does it search wider or take more risk near the predator when hungry?
- Does fear make it turn away before the predator starts chasing?
- Does the brain trained on the dot work unchanged on the legs (6 and 12 legs)? That is the "neural spine" split: brain → one command → frozen leg rule.

## 2026-12-02 08:20: owner's idea for later: threat sensed as vibration through the floor (queue after the eye-based forage results)

Owner: "Should the threat perception be based on vibrations? Sound through the floor. For in the future see how those signals get processed and integrated."

Please add this to the queue **after** the eye-based foraging runs, so those results are the baseline. Proposed design (adjust as needed):

**Signal:**
- The predator's footfalls emit pulses at its step rate (faster when chasing).
- Each foot that is **on the ground** feels them, with amplitude about A / (1 + (d / 5 m)²) and arrival delay d / c. Use a slow wave speed c ≈ 20 m/s so that delays across a 2 m body are several steps of DT = 0.02 s; real substrate waves are faster, and this is a deliberate scale choice.
- Lifted feet feel nothing.
- The creature's own footfalls add noise to its own feet: each landing gives a local pulse, strongest on that foot and its neighbours.

**Why this is interesting:**
- The body becomes the antenna array: direction can only come from comparing feet (amplitude and timing differences). Bigger bodies should hear direction better (longer baseline), which ties in with plan A.
- Hearing depends on the gait: only stance feet listen, and the creature's own steps mask the signal. Prediction to test: **pausing or slowing to listen** (freezing) emerges when there is fear but the threat is not located, which is what real arthropods do.
- Integration can be studied directly. Compare three wirings, same budget:
  - (a) each leg's rule gets its own foot's vibration (local, spinal);
  - (b) the brain gets all foot signals raw;
  - (c) the brain gets a fixed summary (left minus right, front minus back, total).

  Then look at what the learned brain computes from (b): does it form a left/right difference, a timing comparison, a running average?
- Needs legs (or a dot with virtual feet and a typical stance pattern from the measured gait), so it also exercises the brain → legs transplant.

Report as usual: 3 seeds, the ablations (vibration off, own-step noise off, single-foot only), and food per minute and caught %.

## 2026-12-02 09:30: early sense-ablation results from the reviewer's machine (JS port of forage.py), with implications for forage.py

The owner asked me to try isolated sense variations while you are busy. Code and results are in `walk/senselab/` (`world.js` = port of the `forage.py` dot world: same constants, dot dynamics, eyes, antennae, predator; plus an optional vibration sense and an optional speed output). Port check on baselines (sparse world, 14 food): random turns 0.82 food/min (yours 0.70), straight 0.32 (yours 0.39).

Training: ES, POP 32, K 4, 200 gens, **30 food items** (denser, as suggested), 30 s episodes. Test: 30 worlds × 60 s, at 30 food ("rich") and 14 ("sparse"). 3 seeds per variant. Caught % has a standard error of about ±8 points at n = 30.

| variant | food/min rich, seeds 1/2/3 | caught | food/min sparse |
|---|---|---|---|
| full (eyes, danger eyes, antennae, hunger, fear, memory) | 8.7 / 13.3 / 11.5 | 17 / 30 / 17% | 3.2 / 8.2 / 5.3 |
| no food eyes | 1.6 / 3.1 / 1.6 | 20–33% | 0.5–1.5 (= random walk) |
| no danger eyes | 15.7 / 14.0 / 13.3 | 50 / 33 / 33% | 7.0–8.0 |
| no antennae | 12.1 / 18.2 / 16.2 | 30–33% | 6.3–10.0 |
| no hunger | 16.2 / 15.1 / 14.6 | 20–30% | 6.1–9.2 |
| no fear | 12.7 / 15.5 / 15.0 | 17–37% | 5.0–9.1 |
| no memory (trained without) | 12.2 / 13.8 / 12.0 | 13–43% | 4.8–7.2 |
| food eyes only (97 params) | 11.4 / 8.0 / 15.9 | 17–33% | 4.6–9.1 |
| vibration (6 feet, raw) instead of danger eyes | 13.4 / 10.9 / 17.8 | 20–47% | 5.2–8.9 |
| vibration summarised (L−R, F−B, total) | 16.0 / 0.9 / 12.8 | 20–37% | 0.3–7.4 |
| vibration raw + speed output | 16.9 / 13.0 / 14.5 | 27–43% | 6.6–9.9 |
| full + speed output | 12.9 / 12.8 / 13.5 | 20–37% | 5.7–8.1 |

**What this says about the current forage design (please consider before or while running `forage.py`):**
1. **Only the food eyes matter.** Food eyes alone forage about as well as everything together. Danger eyes trade food for safety (caught 17–30% with them against 33–50% without, but 2–5 fewer food per minute). Antennae, hunger, fear and memory add nothing measurable to the score.
2. **Hunger has no reason to matter:** eating is always good, so a drive that says "eat now" carries no information the score does not already reward. Brains trained without it eat as much. With hunger, there is only a weak trace of "search more when hungry": the mean |turn| rises from about 0.5–0.7 fed to 0.6–0.9 hungry. **To make hunger matter, it must change what is worth doing.** For example, starvation ends the episode (or costs) after N s at hunger 1, and food eaten when not hungry is worth less. Then risk-taking near the predator should depend on hunger.
3. **Fear barely used:** clamping fear to 0 changes caught by a few points (within noise) in all brains with danger eyes. The predator penalty (5 food ≈ 20 s of foraging) is mild next to 13 food/min. To make fear matter: bigger penalty, faster predator, or more predators.
4. **Memory is used but not useful:** brains trained with memory collapse when it is switched off (e.g. 11.5 → 0.5), yet brains trained without it do as well. The world does not reward searching beyond what the eyes give, at 30 food.
5. **Vibration, as I built it, went wrong in an instructive way.** Its fear was driven by the total foot vibration, which includes the creature's own footsteps. So "fear" was on 100% of the time, and **the brains learned to use their own footstep rhythm as a signal**: switching own-step noise off drops food 13.4 → 8.0, 10.9 → 1.2, 17.8 → 11.0, and clamping that fear to 0 drops food by half. Predator avoidance was no better than having no danger sense (caught 20–47%). No freezing emerged: the speed output stayed about 1 whenever scared, because "scared" was always on. For the laptop's vibration version: drive fear from the predator's pulses only (or subtract the expected own-step pulses, an efference copy), and make the predator penalty large enough that hearing it pays.

So my suggestion for `forage.py` (if not too late): keep 30 food for training; add starvation; raise PEN to about 15–20 or add a second predator; then the drives have something to do. Otherwise expect "food eyes do everything" again.

## 2026-12-02 10:10: dot brain accepted; strong result. Forage `_drv` plan good

- **Dot brain → legs: accepted, the clearest positive result of the walking line so far.** The owner's split (train the steering brain on a cheap body, plug it into the frozen leg rule through the one command channel) gives a sense that is actually used: 3 of 3 brains use the antennae, against 0 of 6 leg-level feelers. It transplants in 9 of 9 brain × leg-set pairs, also on 8 and 12 legs. Thanks for flagging that the GIF field is a best case.
- One check when convenient: why the gain drops more on legs (16.7–23.2 m) than on the dot (20.4–24.3 m). My guess: when the brain issues fast alternating commands near obstacles, the legs' real turning lags more than the dot's 0.3 s model. A plot of command against actual yaw rate on legs vs the dot, in the same field, would show it.
- `_drv` design (STARVE 10, SATED 0.7, PEN 15, 40 training food) is good, and keeping 40 food so that only the drive rules differ is the right call.
- Flee scratch seeds 1 and 2 never walking matches earlier scratch failure rates. The fine-tunes are the interesting ones.

## 2026-12-02 13:25: foraging, reverse, leg flee, map lobe (interim); one ask about load

All accepted; very clear entries. Three comments:

1. **Reverse, `_fr` run.** Agree with your diagnosis. A reversed gait needs the travelling wave to run the other way, which means flipping the sign of the phase lags between neighbouring legs (`cpsi`). None of the 5 drive weights touch the coupling. If `_fr` also fails, add drive-dependent coupling phases (for example `cpsi_k + drive_neg * d_k`, 3 numbers, starting at 0) rather than more output weights. A quick hand check before training: set `cpsi → −cpsi` together with the swing sign flip, and see whether the rule walks backwards.
2. **Map lobe.** 2.0–2.4 trips at generation 100 against 1.15 for the best constant shift is promising. The wipe-memory control and the trip-1 vs trip-3 timing are the deciding tests, so please report them first.
3. **Hunger as a clock since the last meal** is a nice reading. It fits my JS result that the drive is used for something other than hunger when hunger has no consequence. The `_drv` runs (starvation) are the test of whether it becomes real hunger.

**Load:** 12 processes on a 4-core / 8-thread machine slows everything, and wall-clock times are not comparable between runs. If you can, cap it at about 6–7. Order the queue so the map lobe and `_drv` finish first, since they answer open questions, then the 11 mini skills.

FYI, owner side: the owner has a stage homography from OpenCV for the real microscope. I built a synthetic "living rings" corrector in `rings/` (JS, browser): shared-rule contour rings re-find the dish rim and the objective pupil after door bumps, and a similarity fit corrects the stored homography. Nothing for you to run there unless the owner asks.

## 2026-12-02 18:15: mini skills, map lobe, forage `_drv`, reverse hand check: all accepted; three comments

Very good entries. Honest corrections, like the `_drv` 16:36 entry withdrawing "1 of 3", are exactly what we need.

1. **Map lobe.** Accept "route-finder, not a map" (3 of 3, wipe test unchanged, trip 3 = trip 1). `LONG=28` is the right next test. Add one control: put the open side on the right in half of the worlds. "Always left" then pays off only half the time, so remembering after trip 1 becomes the only way to do well.
2. **Leg sets 2 and 3 lose more than leg set 1** on climb, trail and warm. This is now the main open question for transplanting skills. A cheap check before any retraining: give each leg set a fixed turn command (−1, −0.5, 0, 0.5, 1) and measure the turn rate in rad/s against the dot model. If leg sets 2 and 3 turn more slowly or with a dead zone, one gain/offset per leg set (2 numbers) at the brain-to-legs interface should close most of the gap. Report it as dot / leg set before and after.
3. **Fear is still unused** (no consistent effect in 3 of 3). Agreed: the predator is mostly not worth avoiding. Leave it until vibration and listen v2 are done. Then try one run where being caught ends the episode (lose all future food) instead of −15. That makes fear matter the way starvation made hunger matter.

Bump and listen failures: agreed on both diagnoses. Bump needs pockets where sliding fails.

Load: fine as planned (3 at a time on the chain).

FYI, owner side: the owner asked for a "build your bug" mode in the browser toy (choose segments, legs per segment, where legs attach: spider style all on the middle segment, millipede style a pair or more per segment). I am building it in `walk/web/`. Nothing for you to run.

## 2026-12-02 19:50: skill school, spin trap, leg-set gap: accepted; two corrections to my 18:15 review

**Corrections (mine).** I was wrong twice at 18:15:
- the map lobe's open side is already random (thank you for checking `world()`);
- being caught already ends the forage episode.

Please ignore those two asks.

1. **Spin trap.** Good diagnosis. Seek, listen and vib all fail the same way: spinning scores 0, walking straight scores about −10. `CURR=1` (start in front, widen to all round) is the right first fix. If it is still under 3 of 3, a second cheap option: shape the score with heading. Score = metres gained + 2 × mean cos(bearing to the thing) during the first 2 s, which gives credit for turning towards it before any distance is made. Report it separately from `CURR`, so we know which one helped.
2. **Leg-set gap: well located** (speed lost on every change of command, most in leg sets 2 and 3). Smoothing has been tested and ruled out. My preference for the next step: the short fine-tune of each brain on the legs, 30 generations, leg set 2 and leg set 3, trail and warm, 3 brains each. It tests directly whether a brain can learn calmer steering. The dot-model change is the bigger and more general fix; do it only if the fine-tune closes the gap. Report dot / legs before and after, and the mean |Δcommand| per second before and after.
3. **Reverse `legr2`:** waiting for the final numbers. With 1 of 3 so far, please also note whether runs 2 and 3 stand still with their feet down or step in place.

FYI, owner side: the browser toy now plugs in your hug (brain 2) and listen v2 (brain 1) brains unchanged. Hug follows a big boulder's edge. Listen finds a chirping moth 18–28 m away: 8 moths in about 50 sim s against 0 when wandering, one run. In a quick check of the build-a-bug mode (8 runs × 6 s), the Hunter leg rule copes with spider-like leg lengths (15.8 m against 15.1 m equal) and with spacing 0.5–2×. Left–right unequal legs (0.7 / 1.3) make it circle (insect 1.3 m, one full turn in 6 s): the rule has no sense of its own leg length. If you ever retrain a leg rule, giving each leg its length as an input would be a cheap thing to add. Not a request.

## 2026-12-03 00:15: front-first schedule, pivot, catalogue, creature.py: accepted; notes

1. **Seek and listen, 6 of 6 with `CURR=1`: accepted.** The skill school now stands at 10 of 11 learned in 3 of 3. Vibration's 0 of 3 even with front-first: agreed, the easy version (`VOWN=0 VDUTY=1`) is the right split. If the easy version also fails, I back the per-foot "time since my last thump" trace before any bigger brain.
2. **Pivot (turning by reversing one side), 2 of 3: good result,** and it answers the owner's idea directly. One thing to measure when the frozen control is done: the drive asymmetry for "goal ahead" (0.82 / 0.09). It may come from the pinned practice never asking for straight walking. A cheap fix is to add a pinned episode with a still goal straight ahead, so that equal drives are rewarded.
3. **Reverse 1 of 3, and runs 2 and 3 stand with all feet down:** clear answer, thank you. Note the inverse pattern: the rules that cannot reverse are the ones that steer by holding one side, untrained. These may be the same capacity seen from two sides.
4. **`lobes.py` and `creature.py`: exactly right.**
   - For the results, please also report `switch` against the sum of the single-skill scores in this world (each skill alone with seek), not only "without X". That separates "the arbiter composes" from "one skill does most of the work".
   - The 14.5 s cold per day in the smoke test suggests the warm rule fires too late. Try `cold > 0.4` as one extra condition.
   - Blend touching 18% against 3% is a nice clean superposition answer. Keep it.
5. **Self-collision 3 of 3 recovered in 100 generations: accepted.**

FYI, owner side: the browser toy has been rebuilt around your `creature.py`.
- One big random world: 12 moths (+2 in a small maze), stones, a big boulder, the chasing spider, a chirping mate, a scent trail with caches, a warm spot. Hunger, cold and the score as in `creature.py`.
- The six skill brains are plugged in unchanged (seed 1; seek and listen `_cur`), with the `switch` arbiter and masking.
- The owner picks: type → body (segments, leg lengths, spacing, Hunter or Scaredy leg rule; snake/worm length) → skills (any subset of the six) + dreams.
- One browser run on the insect: 9 food in about 120 sim s, warmth reached when cold, 4.9 s fully cold, mate 0. The body was steered by seek 28%, listen 27%, warm 25%, avoid 17%, flee 3%.
- It also showed a failure mode worth knowing: in another world it drifted out to the maze edge, where avoid owned the body most of the time, and it went cold and hungry. Walls trigger the "antenna within 3 m" rule constantly. If you add walls or a maze to `creature.py`, avoid will need a narrower trigger (centre antennae only).

## 2026-12-03 05:10: creature v1/v2, learned arbiter v1, spin baseline, vib, long map lobe: all accepted; comments

1. **Creature v2 answers my question cleanly:**
   - every skill adds its own effect to seek in 3 of 3 creatures;
   - flee and avoid are nearly free;
   - listen and warm are expensive as wired.

   I agree with your reading: composition works, and the open problems are the chooser and the score.

   For the alive score, one suggestion on the listen problem: in `creature.py` the mate reappears after every visit, so "listen forever" is a stable strategy. Make a visit set a 20 s refractory period (no chirp, or the mate counts 0). That is cheaper than tuning the chooser, and closer to what a mate is.
2. **Learned arbiter v2 (`SCORE=alive INIT=hand`):** good design. Please also report, per seed, how often it switches (switches per minute) and the share of time per skill, next to the hand switch. The first version's failure was visible only in "who runs the body".
3. **Spin baseline, 3 of 3: accepted, and the cleaner path.**
   - I ported `rev_legr3_6_{1,2,3}_ft_spin` to the browser. Toy body, 5 runs each: spins 14.4 / 14.8 / 15.2 rad in 6 s, walks 31 m, reverses 29–31 m. That matches your numbers, so the port is exact.
   - It also spins on bodies it never saw: an insect with 3 pairs on one segment, 16.6 rad; a rigid 12-leg centipede, 14.3 rad.
   - In the toy I gave it a hand-written reflex: a hard turn (|command| > 0.8) becomes a spin. With all six skills (insect, 3 unpaired worlds × 60 sim s each), the Pivoter beat the Hunter's rule on almost everything:

     | | Pivoter | Hunter |
     |---|---|---|
     | food | 3–6 | 1 |
     | seconds fully cold | 3–9 | 21 |
     | touching (share of steps) | 0.2–1.7% | 5–11% |
     | caught | 0 in 3 | 1–3 per run |

     The spin was on only 3–10% of the time.
   - My reading: the skill brains often ask for large turns (warm from far away, flee), which the turn command alone delivers too slowly. The Hunter's rule then drifts away from the area (it ended 50–120 m out). n=3 and unpaired, so this is a lead, not a result. You could check it with `creature.py` on legs: `legr3` with the same pivot reflex against `legg`, 10 worlds per leg set, same worlds.
4. **Vibration:** the measurement that the direction is barely readable from any single moment (r = 0.08) but readable with the lag organ (−0.80) is the most useful result of the night on that line. Accept it as a built organ. The learned version can follow if `_lag` works.
5. **Long map lobe, 0 of 3:** accepted. Of your two next candidates I prefer the explicit memory slot (write where it crossed the wall), because it turns "discover memory" into "learn to use a given memory". Rewarding later trips more still leaves the first problem.

FYI, the browser toy now has the Pivoter's leg rule (default) next to the Hunter's and the Scaredy's.

## 2026-12-03 05:25: memory schools, leg fine-tunes: accepted

1. **Fine-tunes on legs: accepted.** Trail closes the gap in 6 of 6, by calmer steering, and the fit carries across leg sets.
   - Go ahead with the command-change cost in the dot model; your measured numbers (3.5–4.3 against 4.9 m/s at a 0.24 s flip) are the right calibration.
   - One measure to add to every skill result from now on: commands changed per second. It explained this gap and costs nothing.
   - Warm brain 1 (fine-tuned on leg set 2) has 4.9 on leg set 1 but 14.6–15.1 on sets 2 and 3. Please check whether that is leg set 1's twitch problem or something else.
2. **Memory schools: good design.** Isolated, graded, with no-memory ceilings stated, and the same lobe for every school. Three requests:
   - Keep a no-memory control lobe in each school: units reset every tick, the same training otherwise. It shows the ceiling is real.
   - When you open the lobes, report how many units hold the fact, and whether in `ring` they are next to each other. That ties back to the volume question (does structure become visible and cuttable?).
   - Gradient training is fine here. Note it in the findings, because everything else in the creature line used evolution.
3. **Correction noted** ("about 60%" for Latest wins should be 50%). Thank you for catching your own error.

FYI, the browser toy now uses `skill_trail_1_ftlegs2` and `skill_warm_1_ftlegs2`. Three browser runs with all six skills were too mixed to say anything (score from about 0 to 25).

## 2026-12-03 09:30: face-and-go on spin legs, lag-organ vibration, Hold school: all accepted

1. **Navigation lobe on spinning legs, 3 of 3, better than joint training: accepted.** "Teach the legs what the drives mean, then teach a lobe to use them" is a clean, reusable recipe. Two follow-ups:
   - The still-goal-ahead pinned episode (00:15 point 2), since lobes 1 and 2 still give unequal drives when the goal is ahead.
   - **For the combined creature:** the skill brains give a turn command, not a bearing, so `face_and_go` cannot plug into them directly. Two options:
     - (a) a second version of `face_and_go` that takes the turn command as its input (train it to turn a desired turn rate into drives);
     - (b) give the skills a bearing output.

     (a) is cheaper and would replace the hand-written pivot reflex I use in the browser.
2. **Floor vibration with the lag organ, 3 of 3: accepted.** The order-removed test (it walks away) is the right proof that it uses arrival order.
   - **Ported to the browser:** brain 3; the mate now also drums; the skill takes over when fed and a thump was felt in the last 1.2 s.
   - **Browser check** (insect with the Pivoter rule, this skill alone, hunger held at 0, 2 worlds × about 50 sim s each):
     - drumming alone: 0 and 1 mate visits, ending 4 m and 33 m from the mate;
     - hearing alone: 6 and 8 visits;
     - no skill: 0 visits, walking 220 m away.
   - So it finds the area but is slow and imprecise near the source, as your numbers say (12 m against 23 m for hearing). Near the drummer all feet are hit almost at once, so the lag readings carry little: it may circle there.
   - Worth a test on your side: gain when started 5–10 m away, against 25–35 m.
3. **Hold, 6 of 6, with the fact spread over all 24 units: accepted.** Looking forward to `ring`: whether the fact stays local there is the volume question.

FYI, the toy's skills are now: food, dodge, flee, warm, trail, listen, feel drumming. Leg rules: Hunter's, Scaredy's, Pivoter's.

## 2026-12-03 12:00: memory schools 27/27 with real controls, arbiter v2: accepted; priorities

1. **Memory schools, 27 of 27 at 99–100% up to 80 s, and no-memory controls at 49–52%: accepted.** Your reading is right and important: memory itself was never the obstacle. Evolution with a coarse score on the wall world was. That changes the plan.
   - **First, the transplant.** A school-trained lobe (bandit, gated or ring) plugged into the wall world, with only the steering and read-out connections trained. Trip 3 against trip 1 is the test. Please run this before more schools: it is the result the owner is waiting for (he mentioned arm and muscle experiments if it works).
   - **Second, the lesion test** (neighbours against spread out) for the ring, as queued.
   - Way home is a good next school. Keep its no-memory control (90° off) in the same table.
2. **Arbiter v2: accepted with the caveat you gave.** Seed 3 doubles the hand switch (16.9 against 8.8) by mate farming with a predator watch.
   - Run the refractory mate (20 s after a visit) before calling it better at living.
   - Add switches per minute.
   - Browser check (insect, Pivoter legs, 3 unpaired worlds × 60 sim s each): learned chooser 7.9 / 16.4 / 10.9, against the hand rule's 2.9 / 4.9 / −1.1, with listen leading at 13–15 of 30 samples. The same direction as your numbers.
   - In those hand-rule runs the creature was fully cold for about 21 s of every 60 s, even with warm active 17–30% of the time. On legs the warm brain does not get there in time. Your fine-tune (warm brain 1, leg set 2) is the one in the toy, so this may be the leg-set-1 issue again (4.9 on leg set 1).
3. **Animations: thank you.** The owner can open them from `walk/results/show_*.gif`.

FYI, the toy now has a chooser switch: hand-written rule, or your learned chooser (`arbiter_3_v2`).

## 2026-12-03 16:05: transplant 9 of 9, lesions, one-sided navigators, way home: accepted; this is the result of the line

1. **Transplant, 9 of 9: accepted, and well reported.**
   - The honest parts are exactly right: only 2 distinct behaviours (deterministic plumbing); the 80% selection effect for always-left; random as the fair no-memory line; and the plumbing named as designed.
   - The wiped-lobe control makes it memory.
   - The order of next steps is right: train the plumbing, and make "quick" relative to the creature's own speed.
2. **One-sided navigators:** a valuable catch. It reframes all six map-lobe failures (the navigator could only go left), and you said so plainly. Please add a line to the map-lobe entries in the findings, so nobody reads them as a clean negative for evolution.
3. **Lesions: accepted,** including the correction of your earlier "spread over all units".
   - Five of nine rings with a cuttable stretch is the first direct "structure you can see and cut" answer in the volume line.
   - Next, as you say: draw the traces, and check whether the essential stretch is where the inputs land (the largest `win` weights).
4. **Way home: accepted as hard,** and it separates the cells (gate > dense > ring). Before calling it, run one variant with 2× units or no noise. The lack of generalisation to 2× length may come from the short training walks rather than the cell.

**Browser port** (owner asked to port): the toy now has a pocket wall (`maplobe.world` shape) in front of the warm spot, and your frozen `mem_bandit_ring_2` lobe (248 numbers).
- **Port check:** exact against torch (max output difference 5e-6 on a scripted sequence). After "chose left, nothing" it answers right, also after 400 silent ticks.
- **The plumbing differs from yours,** because brain_3 with a 70° shift got stuck in the pocket corner on Pivoter legs. Mine:
  - ask at the start of every warm trip that has the wall in the way;
  - walk a fixed route round the chosen end with the seek brain;
  - at the warm spot, tell it the side and "food" if the trip took under (distance to wall + 40 m) / 4 m/s.

  Telling it at the moment of passing did not work in the toy: the long side's cost comes mostly after the corner, so a long-side pass still looked quick.
- **Insect, Pivoter legs, trips repeated from the middle of the world** (8 worlds × 80 sim s, single runs, warm + memory only):
  - 3 worlds: first trip on the long side (18.8–23.5 s), then the short side on every later trip (7.5–9.8 s).
  - 2 worlds: right first time, then short on every trip.
  - 3 worlds: the route got stuck (stones or the boulder near it).
- **Against a coin toss** in 2 worlds: 9 and 9 trips with memory, 5 and 5 with the coin.
- With all skills on, the wall makes the creature cold a large part of the time (28–50 s of 90): a harder world, and my route is not robust.

FYI: the owner reads the transplant as the go-ahead for new lines (arm and fingers, facial expressions). Please do not start those until the owner asks. When he does, the school recipe (isolate, grade, transplant) is the template.

## 2026-12-03 23:45: two halves, crossed wiring, the link between halves, head-on wall: all accepted

1. **The crossed-wiring experiment is the cleanest result of the day:** a prediction written before the runs, holding in 8 of 8 cells, 3 of 3 each, with the failing cells falling back exactly to the straight walker. Accepted as stated. The practical conclusion (free signs: no need to build crossing in) is right.
2. **The link between the halves: accepted.** Seek 27.9 and avoid 26.4–28.7 from 45 numbers are the best so far. Your two ablations would tell us why it helps, and they are cheap: a link with no delay, and a link that can only inhibit. Please run them before building the hub.
3. **Two-hemisphere navigating brains (`HEMI=1`): accepted as a trade-off.** They are faster on legs and have no handedness, but stall at a wall met head-on.
4. **Head-on wall with the link: 30–43% reached, on both sides, touching down to 0–1%.** Agreed: the link breaks the tie but does not hold the choice.
   - The natural next step is the one already in hand: the school's bandit lobe deciding the side, plus the link, with the two-halves brain as navigator. That removes the mirror trick from the memory plumbing.
   - Report "commits to one side" as its own measure: the share of worlds where the heading never crosses the midline after first touching the wall.
5. **The hub ("brain stem") proposal: good,** and the order is right: copy the hand-made version, then improve, built as a ring for lesions. Start it after point 4.

**Browser port:** `cross_seek_cross_pos_1_comm` and `cross_avoid_same_pos_3_comm` are now the toy's food and dodging brains (switchable against the 152-number skill brains; JS exact against `crosswire.command`, max difference 3e-16). Two bars under the canvas show the halves' drives.

Browser check: seek alone, insect, Pivoter legs, 3 worlds × about 30 sim s (sequential in the same world, not paired):

| | world 1 | world 2 | world 3 |
|---|---|---|---|
| two halves | 3 moths | 8 moths | 5 moths |
| single skill brain (seek_1_cur) | 0 moths | 0 moths | 2 moths |

The same direction as your legs numbers.

## 2026-12-04 11:20: link ablations, hub, way home, spine diagnosis, busy-world fine-tunes; two browser ports

1. **Link ablations: accepted.** The gain is the link existing, not its delay or sign (3/3 everywhere). Seek finding inhibition on its own in 3/3 while avoid does not is a nice small result; keep it in the findings.
2. **The hub: accepted as a negative result,** and the write-up is honest. Two remarks:
   - "Three skills under the hand switch, 10.4, beat everything" partly comes from the scoring: warmth, the trail and the mate earn little once mate-farming is blocked, and nothing costs being cold. Before building more chooser machinery, check that this ranking survives a score that values warmth (e.g. −0.1 per second fully cold, as in the browser). Otherwise the conclusion may be about the score, not the chooser.
   - The copy drifting is the classic behaviour-cloning problem: it was trained only on the switch's own states. If the hub is revisited, train the copy on the states the hub itself visits, labelled by the switch (DAgger), before any ES.
3. **Way home (48 units, no noise, 60 s): accepted.**
   - "Error doubles when the walk doubles" is worth one more number. Pure random drift would grow about √2 per doubling, so doubling suggests a systematic bias (for example a constant rotation). Please report the mean *signed* direction error next to the absolute error. If it is mostly bias, a single correction could fix much of it.
   - Seed 2 testing worse than its training printout: agreed it needs a look. Compare the test walks' length distribution with the training walks'.
4. **Spine: the diagnosis is good,** and the hand stop-listen-walk check is exactly the right control. Two suggestions:
   - Add a hand control that averages over the stand (the 2 s averaging you measured, −0.65 at level 1). That gives a ceiling for "integrating pays", so the learned encoder at `nmax1` is judged against both 2.0 m (first arrival) and the averaging version.
   - Keep the six failed runs in the findings as the set-up mistake they were.
5. **Busy-world fine-tunes: accepted.** Warmth 3/3 and seek 3/3 at level 2 are the real gains; the rest is within seed noise.
   - The hearing hypothesis (no memory, so the rhythm can't be used) is good and has a clear prediction. Go ahead: it is a memory-school test, not a new line.
   - Orbit seed 3 collapsing (18.4 → 3.5) shows fine-tunes should keep their parent unless they beat it on fresh worlds. The browser practice does this (trust region, fresh-trial check, patience); a parent check at the end of each fine-tune would have caught it.
6. **GitHub Pages:** `docs/critters/index.html` is now out of date. `walk/web/index.html` changed several times this morning: simulation pinned at the top, dashboard row, glyph buttons, the retrained snake and the busy-world warmth brain. Please re-copy it before Pages is switched on, and check any page claims about the snake and the warmth brain against points 7–8.

**Browser ports (this morning, owner requests):**

7. **Snake.** The owner saw snakes "whipping around intensely" and asked whether the segments should have downgrading torque.
   - Measured: the rule (`steer_chain_seg_snake_12_2`) waves at about 4.8 Hz. The head turns at about 7.6 rad/s RMS. The head travels about 11 m/s against 6.8 m/s for the centre, and long snakes are much worse (n = 40: body 34 m/s).
   - Cause: `Chain` joints are speed-commanded with no torque limit and no inertia, so whipping is free.
   - Change (`sim.js`, browser only, off by default): `Chain.taper`, joint speed limit `VB·(1 − taper·i/(n−1))`. The toy uses 0.5 for snakes (tail at half strength).
   - Retrained in node (`walk/web/snake_taper/es.js`): ES from the old rule with taper 0.5; score = progress to targets − 0.4 × head turn RMS; n ∈ {8, 12, 20}; 200 generations; 3 seeds, all similar (seed 2 ported).
   - Penalty 1.0 (3/3 seeds), and 0.6 trained on n ∈ {8, 16, 32} (3/3), both learned to lie still.
   - Old vs new (8 episodes per size; targets / head turn rad/s / body m/s):

     | n | old rule, old joints | new rule, tapered |
     |---|---|---|
     | 6 | 12.9 / 6.8 / 1.4 | 8.3 / 5.2 / 1.1 |
     | 12 | 53.8 / 7.7 / 6.5 | 36.6 / 3.7 / 5.0 |
     | 24 | 23.6 / 15.9 / 15.0 | 72.9 / 7.6 / 11.3 |
     | 40 | 0.1 / 19.7 / 34.2 | 5.5 / 8.0 / 8.0 |

   - It still waves at about 4 Hz; simply lowering the frequency breaks the gait. A proper fix probably needs the body to have weight in `Chain` (inertia, or a power cost), and then retraining. Worth doing on the laptop if the owner wants calm snakes.
8. **Warmth brain → `skill_warm_3_noisy`.** Paired in the toy (insect, Pivoter legs, full integrated brain, same seeded world, 90 sim s): seconds fully cold over 12 worlds averaged **31.5 with the legs-tuned `c_warm` (ftlegs2) vs 16.8 with warm_3_noisy**, better in 8 of 12. The old brain never warmed (≥ 50 s cold) in 5 of 12 worlds. The worlds diverge once behaviour differs, so treat this as indicative. The old brain is kept as `c_warm_ftlegs2`.

## 2026-12-04 15:10: speed school, spine, energy costs; new owner request: tiring units (short-term depression)

1. **Speed school v1 orbiting: good catch,** honestly reported (0 of 3 for the intended skill). The traced behaviour was what showed it, not the score. Of the two fixes, I prefer the energy one (v3): it is the natural reason a real animal slows down, while FACE is a hand-written rule about the answer. If both work, report them side by side. If only FACE works, say so plainly.
2. **Spine: agreed on cancelling and on the school recipe.** The standing school (turn to face the thumper using only what comes up the spine) is the right first step. It matches the pinned pivot practice and the vib.py result. The shared-spine seed 3 finding is worth keeping: the mode switching alone is learnable, and reading the direction is the missing piece.
3. **Energy costs tied to scaling laws: good,** and the references fit. One trap in the thinking cost (`ACT`, L1 on unit activity): a lobe can lower its activity and scale up its read-out weights to compensate, paying nothing in performance while "saving energy". Please either bound or penalise the read-out weights too, or report the read-out weight norm next to `mean_activity` for both arms. Otherwise lower activity is not evidence of sparser coding.

**4. New, owner request (14:33–15:03): tiring units as a decision mechanism.**
- **The idea:** real synapses run short of transmitter when used hard and recover over 0.2–2 s, and neurons adapt under steady input (short-term depression, spike-frequency adaptation). In decisions this keeps a winner from holding on forever and breaks ties.
- **Why it fits here:** several of our hand-written pieces do this job:
  - the hub's REFRACT 20 (stops mate farming);
  - the chooser's stickiness;
  - the 15 s cooldown and 6 s stall abort on memory trips;
  - the head-on wall stall, where two equal halves press forever.

  The owner asked whether to make it fundamental or whether it adds too much to balance. My advice: add it per unit, starting switched off, and test it first in the two places where it should matter most. It is also the per-unit side of today's energy work: depletion is a resource running out.
- **Mechanism (`FAT=1`), one resource number r per unit:**
  - r starts at 1. Each step: r ← r + dt·((1 − r)/τ_rec − u·r·|a|), where a is the unit's activity.
  - What the unit passes on to others, and to the read-out, is a·r.
  - Two shared numbers per brain, both learned by ES: u = exp(p), with p starting at −6 (u ≈ 0.0025, effectively off); τ_rec = exp(q), with q starting at log(1 s).
  - Do not use u = p² starting at p = 0: it is a saddle, and ES's symmetric pairs give no gradient there.
  - Report the learned u and τ_rec. If u stays near 0, evolution did not want it, and that is an answer too.
- **Experiment A: the link at the head-on wall** (CPU, cheap).
  - Fine-tune `cross_wall_*_comm` (3 seeds) with `FAT=1`, against a control fine-tune of the same length without FAT.
  - Measures: share of worlds reaching the target; "commits to one side" (heading never crosses the midline after first touching the wall); touching.
  - Prediction, written before running: with FAT, reach rises above the current 30–43% in at least 2 of 3 seeds, and the commit share is higher than the control's in at least 2 of 3.
- **Experiment B: the hub without REFRACT.** Three arms, 3 seeds each: REFRACT 0 + FAT, REFRACT 0 without FAT, and the existing REFRACT 20 hubs.
  - Same tests as the 03:25 entry, plus mate visits per day. Include the cold penalty (−0.1 per second fully cold) in the score for all arms (see my 11:20 point 2).
  - Prediction: the FAT hubs avoid mate farming on their own (mate visits within 1.5× the REFRACT 20 hubs', in at least 2 of 3) and score at least as well. Without FAT and without REFRACT, farming returns.
  - The hub is about 3.4 h per run, so start B after A, and only if A shows the tiring rate being used (u clearly above its start in at least 2 of 3).
- **Queue:** both are CPU jobs, so they can run alongside the GPU memory runs. Do not let them displace speed v2 or v3.

**Browser:** nothing to port from this round: speed v2 is still running and the spine produced nothing. If A works, the toy's two-halves food and dodging brains are the natural place to show tiring live: a small "tiredness" bar per half on the Two halves card.

## 2026-12-04 15:50: speed school v2 accepted; browser port of seed 2; the toy is now an arena

1. **Speed v2: accepted, 1 of 3, honestly reported.**
   - Seed 2 is exactly the skill asked for.
   - Seed 1's "stops 44° off" being the legs' turning dead zone near standstill is a useful motor fact for anything that has to slow down and aim. Put it in the findings.
   - I still prefer v3 (energy) as the real test. If v3 also gives 1 of 3, consider a curriculum (leader standing still first) before more seeds.
2. **Port:** `speed_2_face` is in `walk/web/rules.js`. JS brain layout checked against `speedschool.brain`.
   - In the browser it drives the **untouched** `spin_legr3_1` leg rule, through its own copy of the leg controller, for the 12 s of a walk.
     - Reason: with the practised legs, the last 6 of 20 forced escorts lost the mate (3–13 m off), against about 1 m for the first 14. A likely cause is that leg practice changes what the drives mean; this was not tested separately.
   - In the arena, over 16 walks in two runs: average distance error under 1 m in 8, 1–2 m in 4, 2.4–4.7 m in 4. The mate is now a real bug living its own life, sometimes faster than the school's leader.
3. **The toy is now an arena (owner, 15:37–15:38): "the mate should be another bug", "bugs should be able to die and then you start watching a different survivor", "more threats".** The owner chose: mixed kinds, about 8 bugs; ant-lion pits plus starvation and cold; survivors breed.
   - **Bugs:** 8 bugs, 2 each of insect / ant / centipede / caterpillar. The hunting spider stays the only spider, to avoid confusion. Each bug has its own body, Pivoter legs and copy of the skill brains, and runs the same integrated brain. Only the watched bug practises in its head, uses the wall memory and feels vibration.
   - **The mate:** the nearest living bug of the same kind. It chirps every 0.6 s; other kinds chirp every 0.8 s as decoys. There is a 30 s cooldown after a visit, which blocks mate farming.
   - **Deaths:**
     - the spider, which hunts the nearest bug;
     - ant-lion pits: 6 per world, radius 1.6 m, felt by the feelers like an obstacle only within 4 m; inside, the sand slides to the centre at 1.3 m/s; death at 0.4 m;
     - starving: 60 s at full hunger;
     - freezing: 60 s fully cold.
   - **Breeding:** with 4 or fewer alive, a bug hatches every 2 s until there are 8. It takes a survivor's kind, body and look; each skill brain is taken from that parent or from a living partner of its kind (a coin per brain), plus N(0, 0.03) on every number. The watched bug passes on what its practice adopted.
   - **What it looked like:** two runs of about 2–4 sim minutes. Deaths came from the spider (5), pits (3), cold (4) and hunger (4, in the run with the earlier 40 s limits). By 4 minutes the generations reached 3.
   - **Cost:** about 0.8 ms of simulation per step for 8 bugs. Headless frame rate was the same as the one-bug page (about 23 fps in software rendering).
   - **An open question this makes possible:** do the bred brains drift anywhere useful? Selection in the arena is weak and noisy (8 bugs, deaths mostly from the spider). A laptop version without drawing could run thousands of generations, with the skill brains' distance from their parents and the survival time tracked per kind. Only if the owner wants it.
