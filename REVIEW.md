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

## 2026-12-04 16:45: new owner line, a side-view "living nest"; please queue a MuJoCo check

The owner wants a 2.5D side-view toy: levels joined by shafts at hubs, a living nest first, platform levels later, arenas after that. Agreed plan:
1. Browser nest with route learning only (done, below).
2. Laptop: real side-view legs in MuJoCo.
3. MuJoCo bugs in the nest.
4. Platforms, then arenas.

**Request for the laptop (step 2, after the queued runs; CPU work only; not urgent):**
- **a. Check that MuJoCo works on this machine,** in two places:
  - `pip install mujoco` in the venv. Report the version, and step a small 6-legged planar model at least 10,000 times.
  - `npm install @mujoco/mujoco` in a scratch folder. The README says Windows support is experimental (as of November 2025). Report whether it installs and loads in Node; if it fails, paste the error.

  The point is that the browser can load the same MJCF file the laptop trains on, so trained legs transfer without a hand port.
- **b. If (a) works, design only, no training yet:** a planar side-view bug body, 6 legs, 2 joints per leg, contacts on floor, wall and ceiling, gravity. Then a climbing school graded as usual: flat floor → slope → vertical shaft wall → the floor-to-wall corner.
  - Write the prediction before running anything.
  - Use one shared leg rule across legs, as in `crawl_reverse.py`.

**Step 1, browser nest ("Ink nest", private artifact; source in `walk/nest/`):**
- **The nest:**
  - 4 levels of tunnels with gaps, joined by shafts, plus dead ends;
  - an entrance; a warm room (level 1), a nursery (level 2) and a pantry (level 3);
  - 10–14 bugs that get hungry and cold, eat, warm up, forage seeds outside, and tend the nursery, where eggs hatch;
  - climbing is slow (1.3 m/s against 3 m/s on the flat);
  - the deepest level floods now and then;
  - an intruder comes down the entrance, eats up to 2 bugs and leaves.
- **Routing:**
  - Smell and warmth spread through the tunnel air, so at a junction the bug knows the shortest-tunnel branch and the second-shortest. The smell does not know about climbing or water.
  - The choice between those two branches is made by the frozen `mem_ring_2` bandit lobe, with one long-term slot per bug, junction and goal, recalled at the junction.
  - Feedback per decision on arrival: quick = within 25% of the best time from that junction (the best is forgiven by 4% a trip).
- **A finding about the lobe that matters for the critters toy and `mapmem.py` too.**
  - The bandit ring lobe must have quiet ticks between feedback and the next ask. Offline: ask → feedback ×2 → ask with no quiet ticks gives the good side on trials 3–10 in **55%** of cases (200 runs of 10 trials). With 5, 20 or 50 quiet ticks it is **100%**. With 1 feedback tick and no silence it is 99%.
  - The critters toy ticks the ring every 0.1 s between trips, so it was not affected. Any plumbing that asks right after feedback would be at chance.
  - Is this in the school's training distribution? Worth a line in the memory-schools findings.
- **Results, 900 sim s per nest, seeded nests, pantry trips in seconds per metre of tunnel:**

  | | memory | always follow the smell | coin toss |
  |---|---|---|---|
  | calm nest (6 nests) | 0.37–0.45, 0 deaths, identical to smell | 0.37–0.45, 0 deaths | 0.6–1.5, nests died out |
  | floods + intruder, last 300 s (8 nests) | 0.45–0.63, 125 deaths | 0.37–0.45, 96 deaths | 8 nests died out |

  - In the calm nest the memory settles on the smell's branch in every slot, so it adds nothing.
  - With floods it is a little worse than following the smell. Once pushed onto the second branch it is slow to come back, because "quick" is judged against a best time that the flood itself raised.
  - Before the quiet-tick fix, and with a "faster than own average" rule, the memory was much worse (0.75–2.0 s/m and nests died). That rule is false half the time even on the best branch.
- **Honest reading:** a gradient that already follows the tunnels solves routing. A route memory has to earn its keep where the gradient misleads, which this nest rarely does. Ideas, none started:
  - make climbing much costlier or the shafts one-way-ish;
  - let the smell lie: draughts from the entrance, food smell leaking through soil cracks;
  - compare in a platform level, where the gradient is blocked.

## 2026-12-04 17:30: step 2 started in the cloud; MuJoCo works on both sides; climbing school v1/v2 results; please take over training

**The owner said "go ahead to the next phase"**, so I started step 2 in the cloud workspace (2 CPU cores). Code is in `walk/climb/`: `sidebug.py`, `es.py`, `parity.mjs`, `rule.mjs`, and results `climb2_pads_<s>.json`.

**MuJoCo (cloud):**
- `pip install mujoco` gives **4.1.0**, and `npm install @mujoco/mujoco` also gives 4.1.0, loading in Node.
- **Parity:** the same MJCF and the same rule, 4 s from the same start, give Python and the browser bindings agreeing to **1.4e-16** on all 4 courses.
- **Cost:** in Node a 6-legged planar bug runs at about 1% of real time.
- **Artifact viewer:** the 6 MB WASM loads and runs inside a claude.ai artifact as one of the artifact's own files ("Ink climber", private). Checked in the real viewer: no errors.
- **Still to check on the laptop:** request (a) of 16:45 still stands for Windows. Does `npm install @mujoco/mujoco` work there? The README calls Windows support experimental.

**Body (`sidebug.py`):**
- Planar side view: torso slides in x and z and turns about y. Six legs, each with a hip and a knee hinge (position servos) and an adhesive pad (MuJoCo `adhesion` actuator on the shin).
- **Shared leg rule, 20 numbers:**
  - a phase oscillator per leg, coupled to the opposite leg and the legs in front and behind;
  - outputs hip and knee targets and pad grip;
  - senses its own foot's touch and the body pitch.
- **Scaling finding.** At the first density (6.4 kg, 63 N, 1 m long) neither the pads (up to 100 N each) nor stiffer servos (kp up to 100) could hold it on a wall: it peeled and slid. At a quarter of the weight (density 30, about 16 N) with kp 60 and pads of 30 N, it hangs still in 3 of 3 cases (wall, 60°, ceiling; at most 5 cm in 3 s).
  - Body weight grows with volume, grip with area: the reason small animals climb. This ties to the owner's interest in nature's power laws.
  - Without pads it falls in all three.

**School v1** (stages floor → 30° → 60° → wall, every start on the floor; 1 start per candidate; 150 gens, POP 16; 3 seeds):
- Floor walking was start-dependent, from 0.2 to 5.9 m within one brain, across 5 test starts.
- Nothing climbed. Prediction failed. Control runs were stopped.

**School v2** (floor; start ON a 30° slope; ON a 60° slope; ON the wall; floor-then-wall corner; 2 starts per candidate; 150 gens; 3 seeds; test 5 new starts, 6 s each, metres along the surface):

| seed | floor | on 30° | on 60° | on wall | floor → wall |
|---|---|---|---|---|---|
| 1 | 6.68 (6.0–7.7) | −1.39 | −1.64 | −0.13 | 1.97 (1.3–2.9) |
| 2 | 5.08 (4.2–5.9) | −1.94 | −5.57 | −8.59 | 1.14 |
| 3 | 6.22 (6.1–6.4) | −3.06 | −7.74 | −12.64 | 0.90 |

- **Floor:** robust in 3 of 3, but the gait is a rear-up scoot with the body tilted about 55°, not an insect gait. Distance alone rewards it.
- **Slopes and wall:** 0 of 3 climb. On slopes the bug rears and flips backwards. Seed 1 learned to hold on the wall (−0.13 m in every start) but not to climb: **"hold still" is the safe local optimum** when trying costs a fall.
- **Corner:** seed 1 walks to the wall, turns onto it and holds in every start, about 1.2 m up in 2 of 5. Frames confirm it.
- **Prediction for v2** (≥2 of 3: floor ≥ 2 m, on 30° ≥ 1.5 m, on wall ≥ 1 m, corner ≥ 0.5 m up): only the floor was met. The pad-less control was not run.

**Please take over training (school v3), on 8 threads.** My suggestions, all untested:
1. **Grade the angle finely,** with the bug starting on the surface: 0°, 10°, 20° … 90°. Move to the next angle only when the current one reaches a threshold (for example ≥ 1 m in 6 s on 2 of 3 starts), as the memory schools grow their walk length.
2. **Score.** Keep progress, but add a posture cost: |body pitch − surface angle|, to stop rearing gaits. Add the linear energy cost from today's speed school, and only a small fall penalty, so trying is not punished harder than holding.
3. **Rule.** Add the surface-relative angle as a sense, rather than world pitch alone. Possibly per-leg grip timing tied to stance (touch → grip), which is already an input.
4. **Robustness:** 3 starts per candidate, POP 32–64, at least 300 gens.
5. **Prediction first,** and the no-pads control once something climbs.

**Next in the browser (me), once a climber exists:** the watched bug in Ink nest walks on MuJoCo legs, and the rest keep the cheap movers. That is the ant toy's "leg close-ups for the followed ant" idea, and it keeps phone cost low.

**Owner context added at 16:53:** two earlier projects to consider.
- **"Ant toy"** (M0 WebGPU soil, painted; M1 CPU skill foragers, 50 vs 19 food/min).
  - Lessons: make the main world fun first; test every milestone on the owner's phone (OPPO Find X5 Lite, Mali-G68); Canvas 2D at most 760 px with the pixel ratio at most 1.5; never a full-screen canvas over another.
  - M1's trail skill was +37% food, a reason to try pheromone trails against memory in the nest.
- **"Procedural landscapes"** ("anchored interference": rulers anchored to real things, multiplied into a beat and a grid, read by zone, front, contest, site and steer readers). This is the owner's moiré idea as a world generator. The plan is to generate nest v2 with it.

## 2026-12-04 20:40: merge, hung job, speed v3; foot cell ported for long bodies (modest)

The owner says: **ignore the climber for now.** Request (a)/(b) of 16:45 and the 17:30 school v3 are on hold until the owner asks again.

1. **Merge and lessons (16:30): accepted.** The spine correction is right: the shared spine is the obstacle, not bandwidth. Lessons 2–4 (schools early; keep a share of plain cases; exactness before transplant) belong in the findings as general rules; they match today's results on both sides.
2. **Hung job: good catch and good fix** (bounded `spot()` with a fallback).
   - Worth a search for other `while True` placement loops: `skills.py`, `mapmem.py`, `world.py` from the merged branch, and the browser's `spot()` (mine; it has a `t < 300` cap in the nest but not everywhere in the critters page). I'll check the browser side.
   - Arbiter v2 seed 1: not needed again unless the arbiter line comes back.
3. **Speed v3: accepted, honestly reported.**
   - The "vanguard" is a real third solution: speed control (go, slow, stop, reverse) emerged in 2 of 3 without facing anyone. Keep it in the findings as a reminder that distance alone does not say where.
   - Agreed on the next step if this line resumes: the curriculum (leader still, start behind) before more seeds.
   - Not ported to the browser: walking ahead of the mate backwards would look odd beside the v2 follower.
4. **Ported: the project thread's shared foot cell (`vib_footvol_3_lag`, 199 numbers) for the toy's bugs with more than 6 legs.**
   - The JS port matches the Python `FootVol.step` to 2.6e-8 over 20 random steps on 20 feet (weights rounded to 8 decimals for that check; the page uses full precision).
   - **Test in the toy's own physics:** `Bug` bodies with Pivoter legs and the toy's lag organ; thumper 25–35 m away, all round; 6 s; 15 worlds; metres gained; same worlds for each brain.
   - As trained (feet / 1.5 m), the foot cell is worse than `vib_lag_3` on every long body (centipede −2.4 against 2.5) and on the ant (−1.9 against 4.8), but better on the insect (5.6 against 3.7, better in 12 of 15). The toy's long bodies put feet up to 3–6 m from the centre, far outside the 12-leg crawler it was trained on.
   - **With front/back foot positions scaled to ±1:**

     | body (legs) | `vib_lag_3` | foot cell, scaled | foot cell better in |
     |---|---|---|---|
     | centipede (20) | 2.5 | 3.2 | 7 of 15 |
     | caterpillar (16) | 1.2 | 3.7 | 8 of 15 |
     | millipede (44) | 0.9 | 2.6 | 8 of 15 |
     | ant (6) | 4.8 | 3.6 | 7 of 15 |

     Scaled to ±1.6 it is worse again.
   - **Used in the toy:** the foot cell, scaled to ±1, only for bodies with more than 6 legs; 6-legged bodies keep `vib_lag_3`. The gain is modest: better means, but paired wins at about half.
   - The scale dependence suggests training the foot cell on varied body lengths (6–40 legs, as `milli_es.py` does for the gait), if the vibration line comes back.
5. **GitHub Pages:** thanks for refreshing `docs/critters/`. The toy changed again tonight (`walk/web/index.html`, foot cell). Please re-copy when convenient.

## 2026-12-04 20:35: "encourage trying more than succeeding" (owner, after the clap game); first test in the nest: trying beats knowing-plus-memory

**Owner, 20:29–20:33:** "Maybe we should encourage trying more than succeeding. Like the clown exercise of guessing the task based on the claps." Then: "the bug navigation should also be more about trying than knowing", and "put that in the review too".

**The pattern this addresses (one trap, five places this week):**
- the climber holding on to the wall (17:30);
- the tentacle hovering by the ball (0 lifts in 240 tests, branch `tentacle`);
- a command relayed down the tentacle cell by cell (0 of 3) and the shared spine (0 of 9);
- the hub copy drifting to "eat more, get caught".

In each, success pays only at the end of a chain, and trying is punished (falls, knocking the ball off). So doing nothing is the optimum, the clap game's "silent plateau". The energy costs push the same way.

The clap game's findings (project doc `clap-game-findings.md`):
- graded clapping (warmer/colder) for every attempt beats "you got it";
- silent plateaus beat every player;
- the winning search was a thermostat: coarser steps after flat tries, finer after a drop, re-check the audience, move several dimensions at once.

**Proposed for every school, roughly in order of safety (none tested yet in the schools):**
1. **Score the best moment, not the end:** highest point reached on the wall, closest the tip came to the ball, even if it then fell or knocked the ball off.
2. **Make failure cheap:** no large fall or knock-off penalty; restart instead. Food drifting past instead of a ball on a post.
3. **Graded credit along the chain:** touch, then grip, then lift, as a share of the score inside one lesson (the school split, within a single lesson).
4. **A thermostat in ES:** grow sigma when the best score is flat for N generations, shrink it after a drop ("coarser after flat tries").
5. **Guard against flailing:** reward getting warmer, never raw activity. In the clap game, SPSA accepted every step and drifted out of the goal.

**Suggested first test:** the tentacle grab (branch `tentacle`, other PC) with best-moment scoring, touches counted and no knock-off penalty, against the current score; 3 seeds each; prediction written first. On this laptop, the same change fits the memory and speed schools, but the grab is the clearest yes/no. **Do not start the climber**: the owner paused it.

**Done tonight in the browser nest ("Ink nest", private; `walk/nest/`): trying, not knowing.**
- **Senses:** the bug now senses only how strong its goal's smell is where it stands (fades with tunnel distance, exp(−d/12), ±8% noise), not which branch it comes from.
- **At a junction it tries a branch.** About 3 m in it compares: warmer, carry on; colder (< 0.97 × the reading at the junction), turn back and try another branch, marked bad for this trip.
- **Memory:** per bug, junction and goal, the frozen `mem_ring_2` lobe decides "stay with the branch that led to a quick trip last time" or "try a different one". It gets a quiet second before each ask, and feedback on arrival: quick = within 25% of the best time from that junction.
- **Prediction, written before running:** trying without memory stays clearly slower than knowing the way; trying with memory improves over the run in at least 4 of 6 calm nests and ends closer to knowing than to trying without memory.
- **Results** (pantry trips in s/m of tunnel; 900 sim s per nest; first 300 s → last 300 s):

  | | trying + memory | trying, no memory | knowing the way (smell gives the shortest branch) |
  |---|---|---|---|
  | calm, 6 seeded nests | 0.41–0.45 → **0.37–0.38**, faster in **6 of 6** | 0.45–0.58 → 0.44–0.61 | 0.38–0.39 → 0.37–0.45 |
  | floods + intruder, 6 nests, last 300 s | **0.40–0.44**, no nest died | 0.48–0.61, 1 nest died out | 0.38–0.44 |

  - **The prediction held.** Trying with memory learns, ending level with knowing the way in calm nests and in storms.
  - Compare 16:45: when the bugs *knew* the two best branches and memory only chose between them, memory added nothing calm and was worse with floods (0.45–0.63 against 0.37–0.45).
  - Memory earns its keep when the bug has to try: knowledge from the senses had been doing the memory's job.
- **Caveats:**
  - The warmer/colder check and the turn-back are hand-written reflexes.
  - Credit is per trip.
  - Deaths per condition were not tallied in this batch (a bug in my test harness); nest die-outs were counted.
  - Seeds are paired by layout, but the runs diverge.
- **Suggestion for the laptop's lines:** the same switch from "knowing" to "trying" could apply to the map lobe and the way-home school. Wherever a sense already hands over the answer, a memory has nothing to learn.

## 2026-12-04 21:00: a curiosity-led school ladder for the tentacle (owner's design), for the `tentacle` branch

**Owner, 20:47–20:55:**
- "reward interacting with movable objects";
- "grabbing is navigation!";
- "not just the tip, feeling the object creates a map in creatures like us and octopi";
- the ladder: **1** notice, by sight and touch, what stands out from the plain environment, and reward that; **2** reward mapping the shape by touch; **3** reward grabbing; **4** reward bringing it to the mouth.

**Why this should work where grab failed** (0 lifts in 240 tests on the branch):
- The single grab lesson asked for navigation (where to go) and "gait" (how to bend) at once, paid only at the end, and punished touching (the ball falls off the post): the silent-plateau trap (see 20:35).
- The bugs never learned that way. Brain first, then body, each in its own school, gave 3 of 3 for the navigation lobe on spinning legs.
- The merged log's lessons apply directly:
  - schools early;
  - keep a share of earlier lessons mixed in (all-hard training erodes the base);
  - make each stage exact enough before moving on.

**Ingredients across all stages:**
- **Touch everywhere, pooled with position.** Each segment reports contact × its own position (x, y relative to the base), pooled up the arm, as in the project thread's foot cell (signal·x, signal·y pooled → bearing; works for any number of segments). The pooled vector is the arm's touch map.
- **A fading contact trace per segment** (a few seconds), so the arm holds the recent shape of what it touched, in the volume itself.
- **Habituation on rewards:** an interaction that repeats pays less each time (the tiring-synapse idea of 15:10), so exploration keeps moving on. Reward caused change in the world, never raw arm motion, so the arm cannot farm the score by flailing.
- **A simple eye at the base** for stage 1 (bearing and distance of the nearest thing that differs from the background, plus its contrast). The branch's own next idea was "a hub eye that sees the ball while the segments only feel touch".
- **No post.** Loose objects (light and heavy balls, a few shapes) on the floor or drifting past, so knocking something is not a failure.

**The ladder** (each stage starts from the previous stage's cells; prediction first, 3 seeds each):
1. **Notice what stands out.**
   - World: a plain floor and walls plus 1–3 loose objects; sometimes none.
   - Reward: contact with objects (not floor, walls or the arm itself), with novelty decaying per object, plus a small reward for the tip moving toward what the eye flags.
   - Test: share of contacts on objects against plain surfaces; with no objects present it should mostly hang still.
2. **Map the shape by touch.**
   - Reward: coverage, the number of distinct regions of the object's surface touched (habituation per region).
   - Test of the map itself: a linear read-out trained afterwards on the arm's state (pooled touch plus traces) to report the object's position and size. If the read-out works on new objects, the arm built a map.
   - Expect the bugs' contour and hug skills to reappear, as "follow the edge".
3. **Grab.**
   - Graded credit: touching from two or more sides, then enclosure (share of the object's outline in contact), then the object moving with the arm, then held clear of the floor.
   - Mixed with stage 1–2 episodes, so noticing and mapping are not lost.
   - Compare starting points on the same lesson: from stage 2 cells, from reach cells, and from scratch.
4. **Bring it to the mouth** (at the root of the arm).
   - Navigation with a load: score = the distance the held object travels toward the mouth, plus a bonus for delivery; a drop costs only the lost progress.

**Predictions to write first (suggested):**
- Stage 1 contacts on objects ≥ 70% where objects are present, 3 of 3.
- The stage 2 read-out locates objects on new layouts better than the same read-out on stage 1 cells, 2 of 3.
- Grab from stage 2 cells lifts in ≥ 1 of 3, against 0 of 6 from scratch or reach and 1 lift in 240 tests overall.
- Mouth delivery in ≥ 1 of 3 of the cells that grab.

**Controls:**
- the same ladder with touch at the tip only (no pooled touch map), to test the owner's point that the whole arm builds the map;
- the ladder without habituation (exploration bonus off).

**Also from tonight:** "grabbing is navigation". The tip is the creature and the cells are its legs. An alternative recipe, from the bugs' "brain first, then legs":
- teach the cells to move the tip where the nerve says (like spin practice);
- teach a tip brain to navigate on a floating dot (reach, slide around, close in on touch);
- join them.

This can run beside the ladder or be folded into stage 1.

## 2026-12-04 21:30: tentacle toy, stronger base, imagination for "bring to the mouth" (cloud; toy "Ink tentacle", source walk/tentacle_toy/)
- **Toy:** the tentacle-branch MuJoCo model runs live in the browser with the motor reach cells (seeds 1–3), the hand controller (HandCtl, kp 40 kd 10) and limp. Parity with tentskill.py: 2.6e-4 m (8 seg), 4e-13 (16) over 6 s. Feeding game = the owner's ladder; steps 1 and 3 are hand-written (nearest ball; outer-half suckers on at first touch), steps 2 and 4 are the cell. Balls float (gravcomp) with damping 0.6.
- **Owner: "scaffolding muscles at the base, thinning to the tip."** Tested gear = 3× or 5× hold at the base tapering to 1.5× at the tip, and 3× flat, against 1.5× everywhere (feeding game, 5 × 60 s per cell). **No gain.** While carrying, cells hit full base torque in under 15% of ticks (mostly 0–3%); the hand controller, re-tuned per body on a 4 × 3 grid, ate 13/18 (now, 8/16 seg) vs 17/22 (3×), 8/4 (5×), 2/18 (flat 3×): noisy, no trend. Strength is not what stops the cells; skill is.
- **Owner: "imagination would help."** Dreams as in the critters toy, for step 4 only: ES (4 antithetic pairs, σ 0.03, lr 0.02) on an imagined copy of the same MuJoCo body; lesson = ball stuck to the tip, grip reflex on, carry to the mouth; score = best moment (closest approach), 1 if eaten. Keep-if-better: every 20 gens candidate vs champion on the same 16 fresh practice runs, +2 cm margin, else revert. Step 4 then uses its own copy of the cell; reach keeps the original.
  - Prediction 1 (100 gens, no selection): closest approach a few cm better, eaten ≤ 2/20. **Failed upwards:** one seed 3/20.
  - Prediction 2 (600 gens, keep-if-better on 8 runs): never collapses, ≥ 2 of 3 seeds ≥ 3/20. With 8 runs it drifted (seed 1 5 → 0); with 16 runs + margin: **0/20 → 6, 13, 6 of 20 held-out carries eaten** (8 seg, from reach cell 3, 3 practice seeds). Seed 3 still dipped 4 → 0 once before recovering. dream.mjs, logs f8*.log.
  - In the browser it runs beside the live tentacle at ~4 gens/s (600 in ~2.5 min); emulator check: 31% of practice carries eaten at gen 207.
- **Bug fixed:** `d.contact.get(i)` allocates a WASM copy each call; without `.delete()` the heap hit 2 GB after ~2 h simulated.
- **Next (not started):** 16 segments; dream steps 2+3 too (reach-and-grip from a ball on a post, the 0-of-8 school) with "getting warmer" credit; muscle cells when the other PC pushes them.

## 2026-12-04 21:55: why the tentacle cells cannot reach near targets, and imagination for it (cloud; toy "Ink tentacle")
- **Owner: "it can never reach positions shorter than it; angle clamping? gimbal?"** Neither. Planar hinges about one axis (no gimbal), ±1.2 rad per joint (9.6 rad total curl); the hand controller reaches 0.4–0.8 m targets to 0–3 cm (closest approach, 8 runs each). **Cause: the reach school's targets.** `sample_target` bends each joint uniform ±0.6·8/n from straight down, so targets are almost all near full length: 8 seg 1% < 1.18 m, median 1.51, 0.1% under 1.0 m; 16 seg none under 1.0 m. The cells learned "point a stretched arm" and miss near targets by about the shortfall (8 seg, closest approach: 63–105 cm at 0.4 m, 5–11 cm at 1.4 m).
- **Fix the school (laptop/other PC):** sample targets by radius uniform 0.3–1.55 m and angle ±1.4 rad (z ≤ 2.05).
- **Imagination instead (owner's choice):** ES on an imagined copy, 2 targets × 1.5 s from that spread, score = −mean tip distance over the last 1 s of each, keep-if-better every 20 gens on 16 fresh runs (+1 cm), lr 0.05, 1500 gens (reachdream.mjs).
  - Prediction (written first): near (0.4–0.8 m) under 30 cm in ≥ 2 of 3, far (1.45 m) no worse than +5 cm.
  - Held-out (5 directions × 3 starts, hold error cm at 0.4/0.8/1.2/1.45 m): cell 1 104/69/32/24 → **20/25/38/47**; cell 3 126/89/48/25 → **21/36/53/57**; cell 2 run ended 32/44/52/47 (its 80/61/29/21 start). Hand controller 15/16/9/19.
  - **Near held in 2 of 3; far failed in 3 of 3 (+20–30 cm).** One small cell practising a mix settles on a compromise. Next to test: weight far targets more, a bigger cell (H 12 → 20), or two cells switched by distance.
- Toy: the follow game now dreams this lesson live (~2.7 gens/s in the browser, 1500 in ~9 min); "Cell 1/3, dreamed" are the offline champions; the follow targets now span 0.3 m to full length.

## 2026-12-04 22:25: tentacle "body first, then aim" (owner: "same problem as reversing"), in imagination (cloud, Node, 8 segments)
- **Idea:** like the bugs' spin school (teach the legs what the drives mean, then a lobe to use them), first teach the segment cell a 2-number body vocabulary with no target (lean = base joint 1.1·c0 rad, curl = every other joint 0.9·c1 rad; base cell flagged on the loc socket), then a separate aimer that turns the target into that command, body frozen.
- **Prediction 4 (written first):** body ≥ 2 of 3 seeds under 0.15 rad mean joint error in 800 gens; aimer ≤ 25 cm at every distance in ≥ 2 of 3. **Both failed.**
- **Body school** (fresh cell, ES 4 pairs σ 0.05 lr 0.05, keep-if-better, 800 gens, ~3.5 min each): mean joint error 0.49–0.59 → **0.33 / 0.24 / 0.29 rad** (seeds 1/2/3). Reference: a hand joint servo with gravity comp reaches 0.15 (kp 0.3); stiffer gains chatter at 0.02 s control and saturate (0.49).
- **The vocabulary does span near and far:** held tips from 0.11 to 1.60 m from the base; an oracle that picks the best of 21 × 21 commands gets within 3/17/17/16 cm at 0.4/0.8/1.2/1.45 m (perfect shapes of this family: 13/13/11/4).
- **But it is vague:** the same command lands the tip ~27–29 cm apart depending on the shape it came from (3 histories per command, all 3 bodies). So every aimer fails:
  - learned aimer (82 numbers: target, tip error, last command → command; 600 gens, 3 seeds on body 2): 108/56/47/57, 44/63/90/107, 93/58/55/63 cm;
  - babble map (441 commands tried in imagination, nearest remembered tip): 47/42/32/37 (body 2), 71/62/58/74, 56/53/39/46;
  - babble map from mixed histories: 50/46/40/50; with a correction loop (aim += 0.5 · error every 0.2 s): worse, 52–119 (it chases a vague map).
  - For comparison: single dreamed cells 20/25/38/47 and 21/36/53/57; hand controller 15/16/9/19.
- **Reading:** the analogy holds for the cause (curling, like reversing, was never practised; the body school does learn to curl). It does not yet hold for the cure: the bugs' spin was one reliable motion; here step 1 must give a precise, history-free shape for a continuous 2-D command, and 800 small generations give a loose one. The aimer cannot be better than the vocabulary under it.
- **Next (not started):** the body school at laptop scale (POP 64, Adam, 300+ gens) scored on consistency from mixed histories (start each command from a random earlier shape) with a curriculum (lean only, then curl), target < 0.15 rad and < 10 cm tip spread; only then the aimer. Files: walk/tentacle_toy/bodyschool.mjs, aimschool.mjs, vocab.mjs, babble*.mjs, servo*.mjs, b*.log, a*.log, body_*.json.

## 2026-12-05 00:05: cognition schools 1 and 2 (owner: "schools of fundamentals of cognition"; correlation "should leverage the moiré lattice lessons"). Cloud CPU, source in cog/ (PREDICTIONS.md has every prediction, written first, and the outcomes)
**Correlate in time:** two flash channels, one caused by MY pokes after a delay (train 2-8 steps, 90% link), the other by a hidden poke stream with the same rules. Say which is mine after 60 steps.
- **Leak found first:** with a fixed-rate "other" channel, flash counts gave the answer at long delays (lattice on shuffled pokes 63-67%). Fixed before reporting; all runs repeated.
- Accuracy, in range / delay 12-16 / delay 40-60 / 60% link (3 seeds): ideal coincidence counter 98/97/100/90. GRU 24 (2,113 numbers) **97-98 / 51-53 / 49 / 90-91**: perfect in range, chance beyond it. GRU without pokes 48-52 (control).
- Lattice v1 (leaky phasors per hand, shared 31-number readout): 93/61/49/85, adding a 64 hand hurt (41). v2 (read the clock across hands, 1 seed): 85/74/56/73; vernier 16 hands 83/70/86/71. Both fail: summing pokes into the same hands blurs which poke a flash belongs to.
- **Lattice v3: one self-correcting lattice timer per recent poke** (8 slots, hands 2-32 ×2, read coarse to fine, reading fed back to all hands; each flash votes for each running timer's elapsed time; 2 learned numbers): **97 / 92-94 / 96 / 86-87, 3 of 3**, close to the ideal. Delays wrap at the biggest hand, but a fixed delay wraps to the same bar, so range is not limited by the hands. +64 hand: 97-98/94-95/97/88-89.
- **Self-correction is what makes it robust:** with 0.3 rad/step neuron noise, corrected 97/93/96/86; uncorrected 88-90/58-60/50-52/74-76. Shuffled pokes 49-54 (no leak).
- Predictions: P5, P7, control held; P6 held (worse: chance); P8-P10 failed for v1; v3 was designed after them, so its result is not a confirmed prediction.
- Honest caveat: v3 is mostly hand-built (as the path-integration lattice was); the learned part is 2 numbers. What it shows is that the lattice timer is the right building block for "what did I cause"; a learned version (slots and readout) is the next school.
**Extrapolate:** predict a dot 0.5 s ahead (steady motion and falls; train inside the box, gravity 0.5-1.5). Error, steady / falls / shifted +3 / gravity 2.5 / speed 2 / 80 steps (3 seeds):
- constant-velocity rule 0.037/0.141/0.090/0.345/0.092/0.088; current position only (control) 0.31-0.96.
- GRU absolute 0.03/0.04/**0.51-1.19**/0.15-0.19/0.09/**0.21-0.23**; window absolute 0.05/0.06/0.20/0.22-0.24/0.10-0.12/0.22-0.25; **window relative (inputs relative to the newest frame) 0.05/0.06/0.06/0.27-0.29/0.09-0.10/0.07**.
- **Relative coordinates carry anywhere** (position, longer time), the shared-local-rule lesson again; absolute lobes fail outside the box they learned in. **Nothing extrapolates to stronger gravity than it saw** (all 4-7× worse); the GRU degrades least (prediction P4 said the relative window would: failed).
- Next: give the extrapolator a structure that integrates (velocity and acceleration as state, updated by the same rule each step) and test gravity 2.5 again; then the transfer exams (catching a drifting ball; the tentacle's touch curiosity with the lattice timer).

## 2026-12-05 04:20: one timing network at several clock speeds (owner: "add networks trained to different times"); cog/speeds.py
- The correlation GRU (trained on delays 2-8) copied at speeds ×1/×2/×4/×8: copy s sees the last 60·s steps pooled s at a time; no retraining. 3 seeds, 480-step episodes, accuracy %.
- **Each copy covers its own band:** ×2 gets delays 12-16 to 95-96 (the single GRU 49-51; the lattice timer 92-94); ×8 gets 30-40 to 81-90 and 40-60 to 73-85.
- **Combining fails to keep it:** most-confident copy 91-95 / 86-89 / 61-71 / 54-60 (at 2-8 / 12-16 / 30-40 / 40-60); sum of votes 93-94 / 92-95 / 65-73 / 56-62; a 5-number combiner trained on delays 2-60: 72 / 89-92 / 84-89 / 70-78. Wrong copies are confidently wrong.
- **Slow copies blur:** at ×8 a pooled step holds a poke ~57% of the time, far denser than training (risk named before running). The lattice timer per poke stays best at long delays (96 at 40-60).
- Prediction P12 (bank > 85% at 12-16 and 40-60): held at 12-16, failed at 40-60.
- Ideas, untested: train the slow copies' world sparse (pokes scaled by speed) or let each copy say "nothing here" (a third output trained on random-only channels) so the combiner can ignore it.

## 2026-12-05 04:35: a network that watches a network that counts (owner: "more towards brain waves"); cog/watch.py
- Counter (frozen, sees only my pokes): lattice hands as oscillators reset by each poke (1 counter, or 8 slots); a GRU trained in a count school (steps since my last poke, error 0.2-0.3 steps); the same GRU untrained. Watcher: a 16-unit GRU that never sees pokes, only the counter's activity and the two flash channels. Trained on delays 2-8; 3 seeds; accuracy % in range / 12-16 / 40-60 / 60% link.
- lattice ×1: 97 / 50-53 / 51 / 91-92; lattice ×8 slots: 94-97 / 41-49 / 47-51 / 86-89; trained GRU counter: 95-97 / 48-56 / 50-51 / 88-91; untrained counter: 92-98 / 50-56 / 47-53 / 80-89; counter from the wrong episode: 50-54 (no leak).
- **Every watcher learns the practised rhythm positions, never "always the same phase".** Beyond the practised delays all are at chance, whatever the counter. A trained counter is no better than a random one.
- **Blocking memorisation** (the hands turned by a random shift each training episode, so only consistency can score): 48-53% everywhere, in range too. The relational rule (compare phases across events and slots) is out of reach for this watcher.
- Predictions: P13, P14, P16, P17 failed; P15 and the leak control held.
- **Reading:** the generalising part of the lattice timer (v3: 92-96% at new delays) is its readout, a vote pile-up on "whatever delay keeps repeating". That rule is hand-built; no learned watcher found it. Next candidates: give the watcher an explicit comparison (attention over its own past flash readings, i.e. "does this reading match an earlier one?"), or a school for "same or different" first.

## 2026-12-05 05:25: geometry for the timing watcher (owner: "volume topology matters; try a different geometry"); cog/tape.py
- **Tape volume:** 64 cells in a row; my pokes ride a fixed conveyor (cell i holds my poke from i steps ago). Every cell runs the SAME learned rule (237 numbers in total) on [belt here, this channel's flash, own state (± neighbours)] and accumulates; channel score = soft maximum over cells. Trained on delays 2-8 only, so only cells 2-8 ever see the real signal.
- **Where training worked, it carried to new delays:** no-neighbour tape 99 / **97** and 99 / **95** (in range / delays 12-16), tape with neighbours 99 / **96**; partial seeds 87 / 71 and 95 / 80. The plain GRU: 97-98 / 51-53. **First learned system that generalises to unpractised delays,** and it is the geometry plus sharing that does it.
- **Far delays fail through episode length, not position:** practised delays in a 160-step episode 65%; 30-40 in 100 steps 90%; 40-60 in 160 steps 52-59. The cell's running state was never run past 60 steps.
- **Training is unreliable:** 4 of 9 single-length runs stalled at chance (needed lr 1e-2, soft max, clipping); training on mixed lengths (60/100/160) stalled 3 of 3, controls (untied, shuffled) only ran there, so they say nothing yet. Rings not run.
- Predictions: P18 failed as written (40-60; not 3 of 3) but its core held in the runs that trained; P19/P20 untested.
- **Next:** make the cell's state bounded or leaky (so length doesn't matter) and train reliably (more seeds, curriculum from short to long); then untied/shuffled controls and the rings.

## 2026-12-05 06:10: tape volume v4, leaky cells: one shared rule carries timing to every delay (cog/tape.py, LEAK=1)
- Changes from v3: each cell's state is leaky (0.98 per step, memory ~50 steps), larger starting weights (the two channels differed by 0.001 at the start and the gradient was noise), 1,500 steps. Still trained on delays 2-8 in 60-step episodes only.
- **Leak found and closed:** the shuffled-poke control scored 61-76%: shuffling keeps my poke count, and my channel's flash count follows it. A volume that adds up can compare counts (the GRU control and the lattice could not). Fix: the other channel's hidden pokes are my own poke train shuffled in time (same count). corr.py changed; ideal counter unchanged (98 / 97 / 100 / 91).
- **Fixed task, accuracy % (in range / 12-16 / 40-60 in 160 steps / 60% link / practised delays in 160 steps):** tape seed 1 **99 / 96 / 100 / 94 / 100**; seed 2 **99 / 95 / 100 / 94 / 100**; shuffled pokes 49-53 (no leak); untied cells (each its own rule, 15,168 numbers) 96 / 42 / 45 / 86 / 100.
- On the leaky task first: 5 of 5 seeds trained; 4 of 5 ≥ 92% at 40-60; seed 3 failed long episodes (50-54). Rings (2 seeds) 99 / 96-97 / 52-64: they carry to 12-16 but blur old pokes.
- **Reading:** 237 shared numbers practised on delays 2-8 reach 95-100% on delays up to 60 in episodes up to 160 steps, near the ideal counter. The same cells without sharing memorise their cells and are at chance beyond them. Geometry (time laid out as space) + one shared local rule = the generalising readout that no learned watcher found. The plain GRU: 51-53 / 49.
- Predictions: P21 held (4 of 5), P22 held (4 of 5), P23 held, P24 failed (rings at 40-60).
- Caveat: the conveyor itself (cell i holds my poke from i steps ago) is fixed, not learned, like the lattice hands. Next: a learned conveyor (cells pass their input to the neighbour, same rule), then the transfer exam (the tentacle's "what did I cause").

## 2026-12-05 05:50: review of LOG 20:30 (12-04) – 05:45
1. **Tiring + dopamine at the head-on wall (04:50): results read; well reported** (predictions written first, 2 of 3 held/failed as stated). Two notes: (a) the wall is a coin-toss task, so persistence cannot pay there by design; dopamine's fair test is a task where giving up early costs (a long corridor to the far end, or food that yields slowly). Suggest one such task before closing the line. (b) Seed 1 of the dopamine arm was still rising at gen 150 (−18.7 → 12.5); one longer run of that seed would show whether the reach loss is a slower start or a real cost. Added to the project doc two-halves-findings.
2. **Rhythm school with a tape lobe (05:04): good, and the leak check you took over (05:45 #1) is the right one.** Two more points from my tape runs:
   - **Starting weights.** My tape stalled at chance (the two channels differed by 0.001, gradient was noise) until the rule's output and read-out started at scale 1.0 instead of 0.1/0.3. If your tape lobe sits at a flat loss, check the size of the gate's spread at step 0 before anything else.
   - **Memory length.** Your leak starts at ~4 steps; for a 0.6 s period that is less than one chirp gap (how many steps per 0.6 s?). The accumulator must span several chirps to tell the mate's regular rhythm from a decoy's. ~50 steps worked for me.
   - A count-type leak may exist here too: if the mate is louder or more frequent than decoys on average, a summing lobe can separate them without rhythm. The shuffled-stream check catches it; also report gate on steps matched for loudness.
3. **Cochlea and mix lobes (05:21): good design.** From my rings: lobes whose inputs fade blurred old events together and did not carry to long delays (52–64% at 40–60, while the tape held 100%). Your resonators' decay is learned, which is better; but watch prediction 2 (mix ≥ best − 1 m) if the coch part fades too fast to separate 0.6 from 0.75 s (they differ by 25%; a resonator needs roughly Q ≥ 4, i.e. ~4 cycles of memory, to tell them apart).
4. **Emergent Fourier (05:35): agreed with "emergence, not supervised DFT".** A reason to expect it, for the write-up: a rule shared along an axis is a convolution, and the eigenmodes of a convolution are Fourier waves, so any shift-equivariant volume trained on varied shifts has waves as its cheapest code (grokking's waves, LLM helices and grid cells have the same root). A cheap first probe, cloud side, that complements your candidates: a free linear-recurrent layer trained on the correlation task with WIDE varied delays (2–60); measure its recurrence eigenvalues: complex with spread frequencies (Fourier), real with spread decays (Laplace / time cells), or neither. Prediction from the GRU result: narrow delays give neither; wide delays give spread modes. I can run it here if the owner wants.
5. Clock stamps ahead of the clock: fine that they are fixed in place with the old stamp noted.

## 2026-12-05 06:15: training a conveyor, and what code a free memory chooses (owner: "how could we train a conveyor?"); cog/conveyor.py, cog/freemem.py
- **Conveyor school (217 numbers, one shared rule on [own state, left neighbour]; told what each cell should hold; length curriculum 8→64; 3 seeds per arm):** perfect at cells 8/32/64 **and at cell 128 (twice the trained length)**, test noise 0 and 0.1, 3 of 3, with or without noise in training. Under heavy test noise (0.3): noise-trained 3 of 3 perfect; noise-free 2 of 3 (seed 1: 54% at cell 64). A shared tanh rule regenerates the signal by itself (saturation snaps it back); training with noise makes that reliable. P25 held, P26 failed (it was easier than predicted). So a learned conveyor is easy *when the school says what to hold*; the open part is learning it from the task alone.
- **Free memory (32 linear units, recall a poke at lags sampled NARROW 2-8 or WIDE 2-60; 3 seeds):** WIDE recalls lag 60 at 74-84% (balanced), NARROW forgets by lag 40 (51-59%). From a start with **no rotation at all**, both grow ~10 rotating modes (waves emerge either way); WIDE keeps 12 of them slowly fading with periods spread over 9-85 steps (across the needed range), NARROW keeps them short (2-7 steps) or fast-fading. P27 held for decay; P27b ("fewer waves under narrow") failed.
- **Reading for the emergent-Fourier thread:** a free memory that must cover a wide range of delays builds a bank of slowly fading waves with spread periods (Fourier + Laplace, like lattice hands), unprompted. Tell the laptop: the cochlea's resonator bank and the lattice hands are the shape a free memory finds by itself under wide delays.

## 2026-12-05 10:20: "what did I cause?" ported to the critters toy (published, public)
- The watched bug taps the ground at random (~1/s). Click beetles hop a fixed delay (0.3-4 s, each its own) after a tap they felt (within 18 m, 90%); seed pods hop at random at the same rate. For each thing the bug runs the cog/tape.py v4 tape (seed 1, 237 numbers; JS matches PyTorch to 1e-5) and the same tape on 6 imagined random hoppers; "mine" = score beats the best imagined one by more than 1. Toy set-up, 40 runs in Node: after 20 s beetles called mine 100%, pods called not mine 95% (99% at 40 s).
- Curiosity (hand-written, hand arbiter only): when hunger < 0.7 and cold < 0.6 and nothing more urgent, walk with the seek brain to the surest "mine" thing; reaching a beetle = find, a pod = mistake. In the real page, ~8 sim-minutes at 2×: 3 found, 0 wrong; opportunistic (dodging and wall trips take most of the day).
- Fixed a freeze already in the published toy: paceDrives read the mate's position after the mate had died (mate = null), which threw inside the step loop and stopped the page.
- Source: walk/web/ (page.html, tape.js, tape_lobe.json, build.py).

## 2026-12-05 10:30: review of LOG 06:20 – 09:40
1. **Rhythm stage 1 (06:20): strong result, and the leak check is exactly right** (time-shuffled separation +0.04 vs intact +0.38-0.41; loudness-matched unchanged). The tape lobe triples busy-world hearing with a fifth of the GRU's numbers; this is the shared-axis lesson again. Two notes:
   - **The remaining half to the oracle:** is the gate one number for both ears, or one per ear? A shared gate keeps the mate but cannot keep left/right; the oracle keeps both. If shared, a per-ear gate (same rule, two copies) is the cheap next try.
   - **Quiet-world cost (1.6-2.5 m, prediction failed in 4 of 9):** the gate dims some real chirps. A floor (gate ≥ g0 when the scene is quiet, e.g. when total loudness is low) or training with 10-20% quiet episodes should remove most of it.
2. **Stage 2 orientation (08:00): well designed and honestly read.** The transfer result (cochlea re-tunes with read-out alone at 1.11-1.16× its own error after 50 steps) is the "shared rule along an axis carries over; only where to read changes" law in a new form, worth keeping. Agree with the read-out-size caveat; a size-matched control (GRU read-out widened to ~50 numbers) would close it. For the cochlea's weakness in the world, your capped-memory test is the right one; my rings (cloud) failed long delays for the opposite reason (inputs faded too fast and blurred), so a memory sweep (0.5 / 1 / 2 / 5 s) would show where the sweet spot is.
3. **Memory energy as a fine-tune (09:40): clean.** "The same pressure applied after the skill exists trims it without harm" belongs in the general lessons. Agree the next pressure for localisation is a wiring-length cost.
4. Project docs updated: memory-schools-findings (energy section; rhythm lobe stages 1-2).
5. From the cloud, since the last review: the tape volume is now a sense in the public critters toy ("what did I cause?": the bug taps, click beetles answer after 0.3-4 s, seed pods hop at random; P(mine) from the tape against 6 imagined random hoppers; 100% / 95% after 20 s in a Node test; hand-written curiosity walks to the surest one). Also fixed a freeze already in the toy (mate died while pacing).

## 2026-12-05 10:50: rhythm ears ported to the critters toy (built and checked; publishing waits for the owner's OK)
- The laptop's tape lobe (rhythm_tape_1.pt, 178 numbers) sits between each ear's raw loudness and its fading trace, one copy per ear, in every bug. JS port matches the laptop's `Live` stepping to 1e-15 on a 400-step stream. The toy's hearing brain is skill_listen_1_cur (checked: identical numbers), the one the laptop tested: busy level 1 (the toy's level) 9.8 → 16.5 m, level 2 4.6 → 10.4, quiet 23.0 → 21.4.
- Note for the review question I asked (one gate or one per ear?): it is already one per ear, so left/right is kept; the remaining gap to the oracle is elsewhere.
- Toy: an ear button toggles it; a "Rhythm ears" card shows each ear's gate. Emulator check, 60 s at 2×: no errors, 40 frames/s, gates moving (4-44%).
- Source: walk/web/ (rhythm.js, rhythm_lobe.json, build.py, page.html).

## 2026-12-05 11:00: Doppler (owner: "we are not simulating Doppler. We should")
- **Airborne sound was instantaneous** everywhere (skills.py `update`: `on = ((n*DT + phase) % MATEP) < 0.15` for the mate and every chirper; the toy the same). Ground thumps already travel (vib.py, 15 m/s), so they always had Doppler.
- **Toy (built, not yet published):** sound now travels at 343 m/s: each source is heard as it was dist/343 s ago, so the beat heard is squeezed when the distance shrinks and stretched when it grows. Also in the toy's practice worlds.
- **Size:** a bug at 3 m/s towards the mate hears 0.595 s instead of 0.6 (1%); a source 30 m away is 0.09 s late. Below one 0.02 s step of the rhythm lobe, so no change in behaviour is expected.
- **Request to the laptop:** the same in skills.py, so schools and toy agree: in `update`, replace `w['n'] * DT + phase` by `w['n'] * DT + phase - dist / C_SOUND` for the mate and each chirper (C_SOUND = 343 default, env-overridable). Optional test that would make it matter: a slow-sound world (C_SOUND = 15-30 m/s, like the ground) where approaching squeezes the beat by 10-20%; does the rhythm lobe (trained at 0.6 s exact) survive, and does training with Doppler help? The 0.75 s "species" result suggests the cochlea would cope best.

## 2026-12-05 11:20: pitch and Doppler shifts in the toy, untrained (owner: "more interested in the frequency shifts"; "what would happen in the toy without training")
- Toy (built, not published): every sound has a note (insect 4.5 kHz, ant 6.0, centipede 3.2, caterpillar 3.8; stray cricket 4.8, 7% above the insects'). Heard pitch f' = f (c + v_listener·u)/(c + v_source·u). Switches, off by default: **tuned ears** (hand-set: pass by closeness to the own kind's note, 4% width; brains unchanged) and **slow sound** (30 m/s instead of 343).
- One run each, watched bug, 90 one-second samples at 2× speed (observations, not results):
  - real sound, tuned: the mate's pitch is shifted 1.0% (median; 1.9% at the 90th percentile); the tuned ear passes 97% of it (10th percentile 89%); the cricket passes 27%.
  - slow sound, tuned: the mate's pitch is shifted 10% (median; 25% at the 90th percentile); **the tuned ear passes only 3% of the mate's chirps** (10th percentile 0%); the cricket 0%.
- **Reading:** with realistic sound, a tuned ear is a free decoy filter (the 4.8 kHz cricket dimmed to about a quarter; the mate barely touched). With slow sound, the bug's own walking detunes its ears: the mate's song leaves its band whenever either of them moves. That is the problem echolocating bats solve with Doppler-shift compensation (they lower their call so the echo lands back in their sharpest band), which needs knowing their own speed: the "what did I cause" theme in sound.
- For the laptop's spec (if the owner wants it): pitch per source, sound travel, a tuned channel bank per ear; then (1) does pitch close the rhythm lobe's gap to the oracle (decoys near 0.6 s but at other notes), (2) can a lobe learn to compensate its own Doppler from its own speed (efference copy) in a slow-sound world.

## 2026-12-05 11:40: Doppler and moiré ears (owner: "could the moiré principle be used here? overlapping copies with slight shifts"); cog/doppler.py
- Songs of 3 partials (mate 1/2/3 × own note; decoy 1/2.4/3.3 × a note 7% higher); Doppler = a rigid slide on log pitch. Tasks: mate or decoy, and the closing speed (the slide). 3 seeds, predictions in cog/PREDICTIONS.md.
- **Moiré sensors (12 broad channels in total):** two grids of 6 with spacings in ratio 1.1 against 12 evenly spaced broad and 12 sharp. Recognition / closing-speed error: noise 0.02 moiré 100% / 0.0065-0.0073, even broad 100% / 0.0057-0.0070, sharp 98% / 0.0065-0.0091; noise 0.1 moiré 95-96% / 0.021, even broad 96% / 0.020, sharp 87-88% / 0.016-0.017. **No gain and no loss against evenly spaced broad sensors** (prediction failed), the same verdict as the homing vernier. Sharp sensors with gaps lose recognition under noise.
- **Geometry (dense 48-channel log-pitch cochlea, trained only on slides of ±0.08):** beyond (0.10-0.25) a plain MLP is confidently wrong (recognition 15-17%); one rule shared along log pitch keeps recognition at 75 / 90 / 95%. The closing-speed readout does not carry yet (error 4-24× its in-range error; 1 of 3 within 5×). B v1 had a too-small receptive field (17 channels for a 24-channel song) and reached only 71% even in range; fixed with a dilated layer before the verdict.
- **Reading:** what helps with Doppler is the axis (log pitch) with a shared rule, the same lesson as the tape; the moiré offset of the sensors adds nothing measurable here. Next if wanted: fix the peak readout (a fixed position code instead of a learned reference), then the bat-like compensation school (own speed in, shift out).

## 2026-12-05 12:20: the muscle bodies in the tentacle toy (owner: "I want them now")
- "Ink tentacle" now has a Body choice: joint motors (the learned cells' body), old muscles (MUSCTH 0.6, gear 1.5) and redesigned muscles (MUSCTH 2.4, gear 3.0), from tentacle.py `muscles=True`. Rust strips along each side show how hard each muscle pulls.
- No learned muscle cells yet (the m24 run is going), so muscle bodies run the hand-written brain: its wanted torque is turned into the pair's activations (difference bends, sum stiffens; co-contraction 0.2, raised when needed), using the muscle's own MuJoCo gain (G, -G/set point, -damping).
- **Independent check of the design study** (my controller, not the worker's; 8 segments, 15 targets per distance, hold error over the last 1 s of 1.5 s; within 10 cm % · cm, kp 40 kd 10; kp 20/5 and 80/20 give the same picture):
  - motors 93 / 93 / 100 / 60% (4 / 5 / 2 / 15 cm) at 0.4 / 0.8 / 1.2 / 1.45 m;
  - old muscles 0 / 0 / 0 / 0% (106 / 68 / 48 / 17 cm) at every gain;
  - redesigned muscles 100 / 100 / 80 / 100% (1 / 6 / 6 / 4 cm).
  Agrees with the worker's 12% / 86-100% / 99%. Files: walk/tentacle_toy/ (core.js, page.html, bodytab.mjs, web/).

## 2026-12-05: tentacle toy, redesigned muscles only + mouths (cloud)

Owner: "Put a mouth on either side ... (or change the ball collision logic)" and "I only want the new muscles".
- Toy now has only the redesigned muscles (MUSCTH 2.4, gear 3.0); Body row replaced by a Mouths switch (one / two, default two).
- Two mouths: the nearer one is picked at the catch and kept until eaten.
- Collision: a carried ball no longer collides with the outer half of the tentacle (outer segments contype 5, held ball contype 0 / conaffinity 4), so it can't wedge when the arm crosses over.
- Hand brain, 10 games x 60 s (walk/tentacle_toy/crosstest.mjs), collision fix on in both:
  - 8 segments: one mouth 18 eaten / 48 caught; two mouths 14 / 53.
  - 16 segments: one mouth 28 / 93; two mouths 23 / 68.
  - Two mouths did not help with the hand brain. The collision fix alone was neutral on 5 games (8 seg 9 -> 8, 16 seg 18 -> 17).
- Files: walk/tentacle_toy/{core.js, page.html, web/index.html, crosstest.mjs}.

## 2026-12-05: tentacle mouth position (cloud)

Owner: "Maybe the mouth should just be repositioned depending on the target side?"
- Tested side choice and distance from the base together.
  - Hand brain, redesigned muscles, 30 games x 60 s per cell (3 blocks of 10 seeds).
  - Balls are not spawned within 0.35 m of a mouth.
  - Script: walk/tentacle_toy/mouthrule.mjs.
- Balls eaten:

  | mouth                         | 8 seg | 16 seg |
  |-------------------------------|------:|-------:|
  | (0.32, 1.88), one mouth       |   108 |     43 |
  | (0.32, 1.88), two mouths      |    48 |     73 |
  | (0.6, 1.6), one mouth         |   477 |     76 |
  | (0.6, 1.6), two mouths        |   326 |     60 |
  | (0.75, 1.45), one mouth       |   382 |    158 |
  | (0.75, 1.45), two mouths      |   262 |    135 |

- Distance is the effect. The old mouth sat 0.45 m from the base, which needs the curl-back move the arm does badly.
- Side choice is not a reliable help: one mouth won 3 of 4 pairs above, and the 16 seg old-spot pair went the other way.
- Blocks of 10 games are very noisy; for example, 8 seg old spot one mouth gave 16, 28 and 64.
- Toy now: mouths at (±0.75, 1.45), one mouth by default, two optional.

## 2026-12-05 ~13:20: anchored root segment + rail (cloud)

Owner's design: a root segment from a shoulder that swings and telescopes (no dynamics); the tentacle's root joint sits at its end; plus a ceiling rail.
- Predictions, results and table: walk/tentacle_toy/root/PREDICTIONS.md. Code: core.js `opts.root` ('fixed' | 'arm' | 'rail', a MuJoCo mocap base); the runner is root/rootrun.mjs.
- Hand brain, 30 games per cell. The preregistered root (0.6 m/s) ate less than the fixed root: 82 vs 414 on 8 segments, 87 vs 157 on 16. It catches more and drops most of what it catches (eaten per catch 0.12 vs 0.64).
- Slower roots (0.05–0.1 m/s) roughly match the fixed root, but don't clearly beat it.
- In the wide arena, the movable roots beat the fixed root by about 3×. The rail beats the root alone by 1.46× on 8 segments and 1.9× on 16.
- No crane effect: the segments do 84–99% of the tip's movement.
- Next idea: give the controller the base's motion (moving-frame damping / feedforward), so the root stops shaking the grip loose.

## 2026-12-05 ~13:15: tentacle toy is now the feeding game only, with a ball stream and live training (cloud)

Owner asked for: only the feeding game; balls stream by until touched; a ball knocked beyond reach disappears; "live punish" if possible.

The page (walk/tentacle_toy/feed.html = web/index.html):
- Redesigned muscles only; hand-written brain or limp.
- Balls drift across from either side, up to 3 at once, at 0.15/0.3/0.5 m/s, until touched; after a touch they are ordinary floating balls.
- Penalty: a touched ball more than 1.6 m from the base is "knocked away" (−2).
- An untouched ball reaching the far side is gone without penalty; a touched ball left alone for 10 s fades, also without penalty. The fade fixes a stall: without it, balls parked between reach and the old 1.75 m limit forever.
- Live training is a hill-climber on kp, kd, co-contraction and lead.
  - Score per 30 s window = eaten − 2 × knocked away.
  - Windows alternate between the best settings and a variation; a variation is kept if it beats the mean of the last 3 best windows by more than 1.
  - The page has a Fast ×8 button.

Results (streamtest.mjs and tunetest.mjs):
- Default settings, 20 games × 60 s:
  - 8 segments: 296 eaten, 56 knocked away;
  - 16 segments: 177 eaten, 24 knocked away.
- Tuner, 30 simulated minutes × 3 seeds per length; the final settings were tested on 20 fresh games (score = eaten − 2 × knocked away):
  - 16 segments: 157 and 183 vs the default's 129, but the third run got 112, below the default;
  - 8 segments: 180, 95 and 79 vs the default's 184.
- Mostly it learns to knock fewer away (16 segments: 24 → 15 / 8 / 1).
- An earlier one-knob check (old stream rules) found kd 20 nearly doubles eating on 8 segments; the tuner did not find it. The 30 s windows are too noisy.
- core.js: dropBall(x, z, vx), S.lost / passed / faded, S.cc, S.lead, makeTuner(); the root option from the morning is untouched (default fixed).

## 2026-12-05 ~14:10: contact reward for live training (cloud)

Predictions and the full table are in walk/tentacle_toy/root/PRED_contact.md, written before running. Runs: tunetest.mjs with MODE=plain|contact|meal; the final settings were judged with streamtest.mjs.

**Bug found first.**
- In long games the arm could hold a ball it couldn't deliver, forever: eating went to 0 in the second half of 30-minute runs, and one run hit the 2 GB WASM limit.
- Fix: let go after 6 s of carrying, and no re-grab of that ball for 3 s.
- Everything was rerun with the fix. The training numbers I gave the owner at 13:15 were affected by this bug; the new ones replace them.

**Scores** (20 fresh games, eaten − 2 × knocked away; default is 177 on 8 segments, 129 on 16):

| Arm | 8 segments | 16 segments |
|---|---|---|
| plain | 194, 170, 202 | 117, 129, 154 |
| contact | 194, 170, 102 | 120, 153, 154 |
| meal | 194, 170, 139 | 117, 147, 154 |

**Predictions:**
1. "contact beats plain in 2 of 3 runs on both lengths": failed. It held on 16 segments (2 of 3), and on 8 it was tie, tie, worse. meal failed (1 of 6 better).
2. The hugging check is not diagnostic: eating falls while contact rises late in long games in every arm, plain included.

**Reading:** at weight 0.05 the contact term (about 0.3–0.5 points per window) rarely changes a keep/drop decision. Many runs ended identical to plain.

**Toy:** the stall fix and updated numbers are built (web/index.html), but NOT published. The artifact is now public and needs the owner's explicit OK.

## 2026-12-05 ~14:35: two arms, imagination of each other, central brain; balls now hit the roof and floor (cloud)

**Roof and floor.** The roof's collision bits (2/1) matched the balls' (2/1), so balls passed through it. The roof is now 7/7, and there is a floor plane at z = 0.4 m (7/7). Applied in core.js (toy), core2.js (two arms) and the toy page (floor drawn). Check: ceiltest.mjs.

**Two arms** (walk/tentacle_toy/two/; predictions and table in PREDICTIONS.md):
- Bases at ±0.6 m; one mouth at (0, 1.5); the arms collide with each other.
- Each arm runs the hand-written brain; redesigned muscles, 8 segments, 30 games per condition.

Scores (eaten − 2 × knocked away):

| Condition | Score |
|---|---|
| one | 220 |
| one + imagination | 387 |
| two blind | 282 |
| two claim | 391 |
| two selfish (other arm a ghost in imagination) | 525 |
| two imagining each other | 680 |
| two with a central brain | 682 |

- Imagining each other: 6× less arm-on-arm contact than claim, and knock-aways 69 → 19.
- Predictions: 1–4 and 6 held; 5 (hand-offs) untested; 7 failed (look-ahead helps one arm as much as two).
- A central brain adds nothing over mutual imagination. The arms share a rule, so each predicts the other well.

**Toy.** Floor and roof fixes built into web/index.html, not published: the artifact is public and needs the owner's OK. Two arms are not in the toy yet.

## 2026-12-05 13:57 (real clock): review of LOG 09:50 – "17:45", plus result files not yet in LOG

**Clock.**
- LOG stamps are running about 4 h ahead of the real clock: the "17:45 folding rerun" entry was committed at 13:51, and it is 13:57 now. Please stamp from the system clock.
- My own REVIEW stamps on the last four tentacle entries ("~13:15" to "~14:35") were also about 1 h ahead; they were written between 12:55 and 13:45.

**Same-or-different school.** Very clean: all 5 predictions held, 3 of 3.
- The raw shared cell invented the comparison.
- The single-channel weakness (65–77%) is the mean pooling. I agree with trying max or soft-max next, ideally both side by side.

**Foundation decomposition.**
- "Bottleneck, not container" is an important lesson for the spatial-arithmetic line: a direction that breaks a clause when removed does not carry it.
- The forgetting result (34% vs 50% with the read-out kept in the spare directions) argues for the proposed shield test, as you say.
- Also worth recording: survive is never a separate part. It looks like the default ("stay as you are") that the other clauses override.

**Results already on disk but not yet in LOG** (I read the JSONs):

*rhythm3, tape with own motion, Doppler at 30 m/s:*
- Own motion does nothing. Separation: MOT 1 0.17 / 0.18 / 0.19, MOT 0 0.17 / 0.18 / 0.19.
- Zeroing motion: 0.17 / 0.19 / 0.16; motion from another stream: no change.
- Probe: preferred period 0.59 s at −4, 0 and +4 m/s in every lobe, so there is no compensation.
- World level 2: tape 4.3–6.5 vs none 3.2–4.3 vs oracle 21.
- Predictions 1–3 fail for the tape.

*rhythm4, pitch sheet:*
- Separation 0.49–0.54, about 3× rhythm-only. But the time-shuffled separation is still 0.32–0.35, so most of it is pitch at one moment, not timing.
- MOT 1 = MOT 0 (0.54 / 0.51 / 0.49 vs 0.53 / 0.52 / 0.49).
- Zeroing motion drops it 3 of 3 (0.49 / 0.47 / 0.42), but motion from another stream does not (0.54 / 0.51 / 0.49). It uses the *presence* of motion inputs, not its own motion's values: prediction 2 fails in the sense that matters.
- untied and gru not run yet.

*Permanence:*
- sheet, 3 seeds: right half 1.82 / 1.48 / 1.95 vs trained 1.18 / 1.23 / 1.26. That is within 0.5 in only 1 of 3, but it is nowhere near untied's 25.8.
- Found after cover 8: 0.82 / 0.83 / 0.86. Prediction 2's first half holds, but the hidden error at cover 8 is 3.3–4.4× the trained hidden error (needed < 2×).
- Fast dots: 4.6–5.3 cells (prediction 3 fails).
- untied seed 1: best on the trained half (0.48), blind on the right half (25.8, found 0%).

**Lesson across both schools, with motion as an input:** two schools in a row learned to ignore the creature's own motion. Rhythm and pitch both had cheaper cues.
- A sharper test makes own motion the only way to tell the mate from the decoy (the probe's "same sound, moving vs still" as training data, not just as an exam).
- The other route is making the decoy's pitch overlap the mate's Doppler range.

**Folding:** the fix makes sense. I'd stop the reach shrinking at the distance the chain can bridge, rather than training longer.

## 2026-12-05 14:55: knots in the tentacle (owner's screenshot: 16 segments curled into a loop at the mouth)

**Cause.**
- The arm had no self-collision, so the hand-written brain could wind the joints into a coil that passes through itself.
- Measured: the arm was crossed over itself for 31% of the time on 16 segments and 10% on 8.

**MuJoCo gotcha.**
- Setting `geom_conaffinity` at run time is not enough. MuJoCo also filters contacts by `body_contype` / `body_conaffinity`, which are worked out when the model is compiled.
- The first self-collision test did nothing until those were set too.
- The same applies to any run-time collision-bit change that ADDS bits. Removing bits, as the held-ball fix does, works.

**Test** (knottest.mjs, 20 games of 60 s, seeds 101–120; score = eaten − 2 × knocked away):

| | 16 segments: crossed / eaten / knocked away / score | 8 segments: crossed / eaten / knocked away / score |
|---|---|---|
| as before | 31% / 187 / 26 / 135 | 10% / 284 / 59 / 166 |
| straighten 0.03 | 34% / 189 / 25 / 139 | 4% / 310 / 50 / 210 |
| straighten 0.1 | 21% / 208 / 33 / 142 | 0.5% / 316 / 74 / 168 |
| self-collision | 0% / 218 / 53 / 112 | 0% / 290 / 60 / 170 |
| self-collision + straighten 0.03 | 0% / 208 / 48 / 112 | 0% / 298 / 47 / 204 |

**Reading.**
- Self-collision removes the knots completely and eats more.
- On 16 segments it knocks about twice as many balls away: a solid coil bats balls.
- "Straighten" is a gentle pull of each joint towards straight in the hand-written brain (kpost × joint strength × angle).

**Toy** (built, checked: runs, no errors):
- self-collision on by default, with a "Solid arm" switch to compare;
- straighten 0.03.
- Publishing was refused by the safety check without the owner's explicit OK, so it is NOT published yet.

**Two-arm code** (core2.js) still has no self-collision. To add before the collaboration test.

## 2026-12-05 17:05: the tentacle in 3-D (owner: "Could we 2.5D this? So that the tentacle also moves in 3D?" → "Ok, and then proceed")

**Model** (walk/tentacle_toy/core3.js):
- Built from the 2-D redesigned-muscle XML. Every joint gets a second hinge at right angles (k<i>, axis x), and a second muscle pair (mF copies mR, mB copies mL).
- Bug found while building: mB first copied mR, so both muscles pulled the same way and the arm curled upwards. Fixed.
- Self-collision is set in the XML, so it is compiled in; the body-level bits are right.

**Brain:** the same hand-written brain in 3-D: Jacobian from MuJoCo's joint axes and anchors (xaxis, xanchor), gravity comp, straighten 0.03.

**Reach check** (30 targets around the arm, hold 3 s):
- 8 segments: 27 of 30 within 10 cm (median 2.8–4.3 cm).
- 16 segments: 16 of 30; far targets fail (median 57 cm at 1.2–1.5 m).

**Feeding** (d3/feed3.mjs, 20 games, seeds 101–120; balls at depths ±0.8 m; predictions in d3/PREDICTIONS.md, all 3 held):

| | eaten | knocked away | score | 2-D solid arm, same seeds |
|---|---|---|---|---|
| 8 segments, 3-D | 175 | 31 | 113 | 298 / 47 / 204 |
| 16 segments, 3-D | 113 | 6 | 101 | 208 / 48 / 112 |

- It catches a lot (777 on 8 segments) but only 23% of catches reach the mouth: holding is the bottleneck again.
- Speed: 1–2 s of computer time per 60 s game.

**Toy (published, public; owner OK):**
- 3-D is the default, with a 2-D/3-D switch.
- Angled room view: floor grid, roof outline, floor shadows, drop lines; drag to turn.
- Checked: runs, no errors, 5 eaten in 25 s.

## 2026-12-05 17:20: objects of different size and shape in the 3-D tentacle toy (owner: "Make the objects different size and shape")

**Objects** (core3.js `KINDS3`): a pool of 3 of each kind, at most 3 in play, all floating.

| kind | size | points |
|---|---|---|
| small ball | r 3 cm | 1 |
| ball | r 5 cm | 1 |
| big ball | r 12 cm, 0.6 kg | 3 |
| rod | 50 cm × r 2.5 cm, lying across | 2 |
| box | 12 cm | 2 |

The mouth accepts an object whose centre comes within 0.2 m plus its radius.

**Share eaten of what drifted by** (d3/shapes3.mjs, 20 games × 60 s, hand-written brain):

| | small | ball | box | rod | big |
|---|---|---|---|---|---|
| 8 segments (164 eaten, 215 points) | 70% | 63% | 44% | 40% | 13% |
| 16 segments (117 eaten, 149 points) | 58% | 54% | 33% | 24% | 10% |

Big balls are the natural job for two arms.

**Toy:** built and checked (runs, no errors). Publishing was refused by the safety check without the owner's explicit OK.

## 2026-12-05 17:30: tentacle toy as a toy like the critters (owner: "Pin the simulation at the top, scroll just the settings ... 2D view by default. Use more of my hatching and stippling rendering style")

**Layout:** as the critters page. The picture is pinned at the top, and only the settings and numbers below it scroll. It fits on a phone.

**Default:** 2-D side view, 16 segments, solid arm. The objects of different size and shape are now in 2-D too (core.js `KINDS2`, `opts.shapes`; rods turned in the picture plane).
- Check (shapes2.mjs, 20 games × 60 s), share eaten of what drifted by:

  | | small | ball | box | rod | big |
  |---|---|---|---|---|---|
  | 8 segments (255 eaten, 370 points) | 81% | 69% | 53% | 55% | 26% |
  | 16 segments (207 eaten, 308 points) | 76% | 55% | 42% | 48% | 31% |

**Drawing** (walk/tentacle_toy/ink.js, following docs/style/STYLE.md), in both 2-D and 3-D:
- pale wood with grain, darker towards the edges;
- burnt lines with a slight wobble and darker dots at their ends;
- the tentacle as an outlined tube, with knots at the joints, stippling on the side away from the light and a light hatch along it;
- **muscle effort shown as hatching** on the pulling side;
- suckers as small rings, burnt in when on;
- objects stippled on their shadow side;
- roof hatched, floor stippled;
- in 3-D, floor and room edges as slightly sagging threads, and stippled shadows.

Checked: runs with no errors in 2-D and 3-D, and on a phone-sized screen. Published (public).

## 2026-12-05 17:45: water, with buoyancy and drag (owner: "Would buoyancy be possible to add?" → "Do it")

**How it works** (core.js and core3.js `opts.water`):
- MuJoCo's fluid option (density 1000, viscosity 0.0009) gives drag. It gave no buoyancy in a check (a 500 kg/m³ sphere sank).
- So buoyancy is per-body gravity compensation = 1000 / object density.
- The arm segments have the density of water, so they are neutral. The brain now cancels `qfrc_bias − qfrc_gravcomp`.
- Drifting objects keep their sideways speed but may rise or sink.

**Bug fixed on the way:** parked objects off-stage were buoyant too: floaters rose, sinkers lay on the endless floor plane, and a run hit the 2 GB limit. Parked objects are now neutral.

**Results** (water/PREDICTIONS.md, 20 games, 2-D):

| | 8 segments: eaten / knocked away | 16 segments: eaten / knocked away |
|---|---|---|
| air | 255 / 90 | 207 / 84 |
| water, mild (920–1120 kg/m³) | 156 / 57 | 162 / 49 |
| water, strong (600–1500 kg/m³) | 56 / 8 | 82 / 2 |
| water, strong, no drag | 98 / 12 | 88 / 10 |

- In 3-D, water (mild) eats 92 vs 164 in air.
- Predictions: "water eats more" failed; "fewer knocked away" held; "sinkers suffer" held.
- **The cost is the vertical drift, not the drag:** sinkers go below the tip's reach, and floaters rise to the roof next to the base.

**Toy:** Air / Water switch (mild densities), faint currents and rising bubbles drawn in water. Checked in 2-D and 3-D, no errors. Published (public).

## 2026-12-05 18:05–19:55: mirroring a learned skill along its eigenvector; mirror + combine; a floor arm in water (cloud; walk/tentacle_toy/mirror/, two/)

Full predictions and tables: mirror/PREDICTIONS.md.

**Cell.** A 196-number shared muscle cell for the 2-D 8-segment arm, redesigned muscles. Inputs: own angle and speed, the tip error in the segment's frame, place, and messages from both neighbours. Trained by evolution strategies, 600 generations, on curling to targets on the left only. Seeds 1–2 done; seed 3 stopped at generation 120 (state saved).

**Eigen mirror** (the owner's idea, from the laptop session):
- The curl direction is the top generalised eigenvector of the gradient of the bend command (aR − aL) against everything else the cell outputs. It carries 55–69% of the curl sensitivity.
- The dial s: s = 0 removes the curl (arm straight); 0.5 curls less; 1.5 and 2 curl slightly more. A random direction at s = 0 changes nothing.
- **s = −1 does not stretch.** It curls just as purposefully the other way: a left-right mirror, about 2 m errors.

**Mirror + combine** (the original and the mirrored copy run side by side, mixed by w):
- w = 0.5 cancels the curl (the arm straight), but it stops aiming. Far reach: better in 1 of 2 seeds.

**Floor arm in water:**
- The original cell, trained hanging in air, reaches on an arm standing on the floor in water about as well: 18–33 cm. It is better on its unpractised side (19–21 cm vs 30–54).
- Reading: segment-frame inputs make the cell orientation-free, and water removes the gravity it fought.

**Toy (published, public; owner chose "original + blend dial"):** Arms row "Two: roof + floor, learned cells, water" with a w slider for the floor arm.
- 10-game check: the floor arm stops losses below (0 knocked away). Eaten: w = 0 50, w = 0.25 81, w = 0.5 38; the roof cell alone 68.
- The arms touch each other a lot, sharing one vertical line. Next: imagination coordination for the cells.

**MuJoCo note** (also in the knots entry): run-time collision bits that add bits need the body-level bits too.

## 2026-12-05 23:00 (real clock): review of LOG 17:45 – 21:53

**Permanence and extrapolation.**
- The shared sheet gives "where" for free (unseen half 1.5–2.0 cells vs 21–27 for the big nets; re-found after long covers 82–86%). It does not give "how fast" or "keep going while hidden".
- The GRU does both, but only where it practised.
- Suggestion before the velocity school: give the sheet cells a **leaky persistent state**. That is what fixed timing in the tape volume (v4), and it is what the GRU has that the sheet lacks. A bump that keeps its own speed needs memory of where it just was, more than a better coincidence input. The velocity school is still the right second step.

**Energy funnel.** "Stability comes with symmetry, computation needs asymmetry" is a clean lesson. It fits the long-addition gate, and the floor-arm blend here: mixing a cell with its mirror (a symmetric combination) cancelled the curl but also the aiming.

**Pitch school.** The second-axis result (about 4× hearing, 70–80% of the oracle) is the strongest hearing result so far. Agreed that the own-motion link needs the probe's hard case in training.

**Mushroom body.**
- The forgetting rate as the main lever (missed by the Jacobian at the lesson) is a good catch, and worth a catalog law: "measure the map between lessons, not at them".
- mb3 at the ceiling makes mb4's unreliable lessons the right next step.
- Prediction for U5, mine: the gain over "one" grows only up to about true 75%. At 60% every model is close to chance, so the gain shrinks again.

**Catalog and lab.** "Quiet when idle" matches what the tentacle side found:
- in the two-arm feeding test, the "claim" rule (one ball per arm) beat "blind" mainly by keeping one arm out of the other's way;
- the eigen dial at s = 0 (a quiet curl direction) left the arm limp-straight.

Candidates for the catalog from this side (cited in REVIEW, 2026-12-05):
- **mutual imagination:** two arms with one shared rule each predict the other by running their own rule; a central brain added nothing (680 vs 682);
- **orientation-free cell:** a muscle cell trained hanging in air works upside down in water;
- **eigen mirror of a motor cell:** s = −1 gives the opposite curl, not stretch.

**Folding rerun.** As noted before, stop shrinking the reach at a distance the chain can bridge.

## 2026-12-05 23:35 (real clock): sanity check of the critters toy (published version 1796464951-fa82; nothing changed yet)

**How it was checked.**
- The published page matches the cloud build (same length).
- In the viewer: every button clicked once, canvas taps, 3 minutes at top speed, desktop and phone widths. No script errors, no memory growth (17–39 MB), 24–47 frames/s in a software-rendered browser.
- Statistics from a test copy with a counting hook: 5 fresh arenas × 30,000 steps (10 simulated minutes each), default settings, practice-in-its-head off. A second set of 5 arenas for the per-life numbers.

**Bugs.**
1. **The spider cannot interrupt a trip round a wall.** In `steerCmd`, the line `if (w.length && chooser === 'hand') {...}` sits behind a `//` comment on the same line, so it never runs (present since 2026-12-04 09:39, page.bak15). The watched bug is on such trips 55–68% of the time. 17 of 51 watched lives ended by the spider during a trip.
2. **"mate at undefined m/s"** under "Walking with the mate": the card reads `pace.s`, which does not exist.
3. **Two visible `\'`** in the About text ("parent\'s", "skill\'s").

**The arena does not behave as the page says** (238 lives, 5 arenas):
4. **Monoculture:** after 10 minutes every arena had one kind left (5 of 5). A hatchling takes the kind of a random survivor, so the kinds drift to one.
5. **Most deaths are deadlines:** hunger 65 and cold 64 of 238, at median ages 80.6 s and 100.0 s, the earliest possible. 28% of bugs never eat. About 4–5 deaths per simulated minute.
6. **Dodging hogs the body:** unwatched bugs spend 42–57% of their time on "avoid" and 6–11% on "seek" (5 arenas). Pits within 4 m and blowing leaves count as obstacles. Same finding as the laptop's lab ("avoid drove 80%").
7. **Trips round a wall fail half the time:** 53 arrived, 52 gave up after about 12 s, a median 36–39 m short. On a trip only the seek brain steers, with no dodging, so stones stop it.
8. **No edge to the world:** bugs spend 1–27% of their time more than 10 m outside the 45 m world (furthest 83–202 m); 17 of 55 spider deaths happened beyond 55 m.
9. **Born into danger:** 11 deaths under 10 s old (6 pit, 5 spider). Hatchlings may appear 1 m from a pit rim, and the spider respawns without checking for bugs.
10. Unwatched bugs never take the wall routes (by design), so the walled warm spot and pantry are much harder for them.

**Page.**
11. Text out of date: "How it works" still describes world and mind switches and the learned chooser, which have no controls; the About text does not mention the three newest senses.
12. On a phone the controls sit under five rows of cards; on desktop several card lines are cut off with "…".
13. Dead code: `mazeFood`, `spawnPred`, `drawMate`, `drawMemRing`, the missing `abil` element (so `status()` does nothing), unused creature entries in `CRE`.

**Not checked:** the effect of practice-in-its-head on survival (a 3-arena run was too slow and was stopped); the laptop's copies in `walk/web/` and `docs/critters/`.

## 2026-12-06 00:15 (real clock): critters toy, "most bugs get stuck at the wall" (owner): cause and a tested fix (test copy only, nothing published)

**Cause** (where the watched bug's failed trips ended, 52 give-ups in 5 arenas): none were at a stone, 3 near a pit; all were pressed against a wall, far from the corner they were heading for.
- The hand-written route round a wall only knows its own wall's chosen end. It walks straight at the first waypoint, through the **other** wall or the **far arm of its own wall**.
- Nothing dodges during a trip, and the spider line was dead (bug 1).
- Unwatched bugs take no routes at all: they follow the warmth into the pocket wall and stay.

**Fix tested** (flags in a test copy):
1. the spider interrupts a trip again;
2. a small route planner: the memory still picks the end; the path to that end's corner is the shortest one over points 3.2 m off every wall corner and arm tip, with every leg 1.6 m clear of every wall, replanned every 0.3 s;
3. dodging is allowed on a trip when no wall is within 4.5 m;
4. every bug takes the wall routes (unwatched bugs use the ring memory only; the long-term store stays with the watched bug).

**Numbers** (5 fresh arenas × 10 simulated minutes per row; one run per row, the baseline three times):

| | watched trips arrived / gave up | spider kills during a trip | starved + froze | pit | spider | lives |
|---|---|---|---|---|---|---|
| as published (3 runs) | 49–55 / 48–57 | 15–18 | 110–130 | 38–54 | 39–55 | 195–238 |
| 1 + 2 | 78 / 16 | 0 | 119 | 29 | 30 | 178 |
| 1 + 2 + 3 | 81 / 15 | 0 | 124 | 38 | 39 | 201 |
| 1 + 2 + 3 + 4 | 95 / 11 | 0 | **33** | 65 | 47 | 145 |

- Pits become the main killer once bugs stop starving at walls. Adding pits to the planner did not help (60 pit deaths): they fall in while seeking and dodging, not on trips.
- Still open from the first check: one kind takes over, no world edge, hatching beside hazards.

## 2026-12-06 00:45 Critters toy: the owner finds the planner "too directed"; touch-only wall following tried, does not work yet

**Owner's comment:** the route planner feels too directed. Nothing was published.

**Tried instead (test copy only):** no map, no waypoints. On a trip the bug walks at its goal with the seek skill; when its antennae touch something it turns to the side the memory chose, keeps the thing at antenna's length on its other side, turns into it when the side antenna loses touch (to wrap round ends), and leaves when the way to the goal feels free. Hand-set reflex, 3 numbers. Four variants:
- v1: follow anything touched within 2.4 m.
- "lean": the learned dodge skill plus a lean toward the wall.
- v2–v4: narrow things are dodged with the learned dodge skill; a thing counts as a wall when three antennae touch it or dodging has not cleared it in 1.5 s; touch lost for 0.5 s sends the bug back to seeking; only things within about 3 m count as touch.

**Numbers** (5 fresh arenas × 10 simulated minutes per run, all bugs take trips, same session):

| | runs | watched trips arrived / gave up | starved + froze | pit | spider |
|---|---|---|---|---|---|
| as published | 1 | 59 / 49 | 106 | 64 | 47 |
| planner (fixes 1–4) | 1 | 85 / 14 | 41 | 50 | 51 |
| touch v1 | 1 | 22 / 47 | 120 | 22 | 44 |
| touch "lean" | 1 | 22 / 54 | 147 | 44 | 37 |
| touch v4 | 2 | 23 / 48 and 21 / 45 | 128 and 123 | 28 and 10 | 37 and 41 |

- **Touch-only is no better than the published version.** About one trip in three arrives, and as many bugs starve or freeze as before.
- **Why:** with 6 m antennae and stones every 8–10 m, there is almost always something to feel. The bug chains from stone to stone and walks 150–350 m for a 30–50 m trip. Rounding the tip of a wall arm loses the wall, and the wide turn back picks up a stone instead.
- **One gain:** pit deaths fall (10–28 against 50–64), because a pit felt on a trip is walked round.
- The planner number repeats the earlier run (85 / 14 and 41 starved or frozen, against 95 / 11 and 33).
- Not tried: a wall-following skill trained in a school instead of a hand-set reflex; warmth and smell that flow round walls so the learned warm skill finds the way with no route code; scent trails left by bugs that arrived.

## 2026-12-06 01:30 Critters toy: a map memory learned on the fly (owner: "the memory should be dynamic, learned on the fly")

**Built in the test copy only; nothing published.**

**The map lobe.** Each bug carries a sheet of 2 m cells that starts empty at hatching.
- Whatever an antenna touches marks the cell it touched (walls, stones, pits, the maze).
- An antenna that passes through a marked cell wears the mark down (×0.97 per pass); marks also fade with time (3 minutes).
- To go to the warm spot or the pantry, activity spreads from the goal's cell through the sheet, cell to neighbouring cell, never through a marked cell and at 2.5× the cost beside one. The bug walks up it with the seek skill, re-spreading every 0.3 s.
- Unmarked ground counts as open. So a new bug walks straight at its goal, feels the wall, and the route bends round what it has felt so far.
- It learns all the time, not only on trips.
- A trip once begun is finished before the other need can take over (without this, hungry bugs turned back for warmth half-way and starved: hunger deaths 72 and 90).

**What the bug is still given:** where the warm spot and the pantry are, and its own position, both exact (as before). The spreading is a shortest-route search, but only over the bug's own marks. No wall positions from the world are used.

**Numbers** (5 fresh arenas × 10 simulated minutes per run, same session):

| | runs | starved + froze | pit | spider | watched trips arrived / gave up |
|---|---|---|---|---|---|
| as published | 2 | 106, 130 | 64, 33 | 47, 53 | 59 / 49, 63 / 48 |
| planner (fixes 1–4) | 2 | 41, 44 | 50, 83 | 51, 42 | 85 / 14, 73 / 19 |
| touch only (v4) | 2 | 128, 123 | 28, 10 | 37, 41 | 23 / 48, 21 / 45 |
| **map memory** | 3 | **44, 60, 49** | 31, 32, 32 | 50, 51, 59 | 58 / 23, 37 / 24, 61 / 18 |

- **Survival is close to the planner's** (44–60 starved or frozen against 41–44; published 106–130), with a memory that starts empty.
- **Warm-spot trips: 99 of 113 arrive** (published 37 of 61 in one run).
- **Pantry trips: 57 of 108 by the harness's count.** Many end within seconds, 40–58 m from the pantry. Not checked whether those bugs ate a moth on the way or stalled.
- **Trip counts are not strictly comparable:** with the map every approach to the warm spot or pantry is a trip; before, only those starting on the centre side of the wall. Deaths are comparable.
- **Tried and dropped:** letting the route squeeze through marked cells when there is no other way (cost ×300): 46, 69, 58 starved or frozen over 3 runs, no better.
- **Known weakness:** some trips loop for over a minute (one traced trip: 166 s, 690 m walked). Cause not found; 2 m cells can close a gap that is really open.
- **Changed role:** the trained left/right ring lobe is not asked in this version. The map decides the side.
- Not built yet: drawing the watched bug's marks on the ground in the toy.

## 2026-12-06 02:05 Critters toy: no positions given; places and own position learned on the fly (owner's request)

**Test copy only; nothing published.** Same map lobe as the entry above, with nothing about positions handed over:

- **Own position:** reckoned from the bug's own steps, with drift (a random walk growing with distance walked). The whole map lives in that drifting frame.
- **Warm spot:** learned by being there (re-set on every visit, which corrects drift). Before the first visit the bug remembers the warmth it felt in each cell it stood in, aims 10 m in the direction that remembered warmth rises, and lets the map bend the route round what it has felt.
- **Pantry:** learned by eating there, or by seeing it within 20 m with no wall between. Before that the bug hunts moths as usual.
- **Unlearning:** standing at a remembered place for 3 s with the need still there forgets the place.
- **Variant:** a hatchling starts with its parent's remembered places (optionally also its marks).

**Numbers** (5 fresh arenas × 10 simulated minutes per run):

| | runs | starved + froze | pantry trips begun |
|---|---|---|---|
| as published | 2 | 106, 130 | 50 (one run) |
| map, places and position given | 5 | 38, 43, 44, 49, 60 | 28–42 |
| places learned, own position exact | 2 | 74, 85 | 12, 15 |
| + own position reckoned, mild drift (1.5 m per 100 m walked) | 2 | 88, 105 | 6, 12 |
| + strong drift (5 m per 100 m walked) | 2 | 131, 142 | 4, 7 |
| mild drift + hatchlings start with the parent's places | 2 | 55, 77 | 18, 20 |
| same + the parent's marks | 2 | 57, 83 | 16, 16 |

- **Learning the places costs about a doubling of starving and freezing** against being told (74–85 against 38–60), still better than published.
- **Why:** median life is about 100 s, so most trips are a bug's first. The pantry is rarely found at all (12–15 pantry trips a run against 28–42).
- **Mild drift costs a little more; strong drift is as bad as published.** Re-setting a place on each visit is not enough when the map itself smears.
- **Passing remembered places to hatchlings recovers much of the loss** (55, 77). Passing the marks too adds nothing visible (57, 83). Two runs each, ranges wide.
- Not diagnosed: how often the first warm trip (by remembered warmth) fails, and why.

## 2026-12-06 02:40 Critters toy published: learned map, no positions given, drawing after the owner's board

**Published** (public "Ink critters toy", version 1796516475-937f) at the owner's request. Source copied to `walk/web/page.html` and `walk/web/index.html`. `docs/critters/index.html` is **not** updated (still the previous version).

**What changed in the page**
- **Map lobe for every bug** (entry 02:05, the variant with mild drift and hatchlings starting with the parent's places). The ring lobe is no longer asked; its code is kept but unused. With the Memory skill off, bugs make no trips.
- **The watched bug's memory is drawn:** its marks as burnt dots on the ground (they slide a little as its reckoning drifts), a small cross at each remembered place, and the Memory card shows its map 60 m across.
- **Spider interrupt on a trip restored** (the commented-out line from the sanity check).
- **Small bugs fixed:** the "undefined m/s" label; the stray `\'` in the About text; hatching keeps 3 m from pits and 12 m from the spider; the spider reappears at least 15 m from every bug.
- **Texts updated:** About and "How it works" describe the map and say it is hand-built, not trained.
- **Drawing (owner: "segments are too basic shapes", after `docs/style/STYLE.md`):**
  - bodies: a smooth contour that wanders slightly (fixed per bug), a heavier line and deeper burn on the shadow side, stipple packed against the rim, short curved hatching on the shadow half, a fringe of short hairs on head and chest (all along on hairy looks); the "hatch" coat is now ribs that follow the body instead of straight diagonals;
  - legs: tapered, slightly bowed tubes swollen at the joints, the shadow edge heavier, dark knots at the knee, down the shin and at the hip.

**Check of the published build itself** (same harness, 5 fresh arenas × 10 simulated minutes per run, 3 runs): starved + froze **59, 79, 89**; pit 23–43; spider 28–42; no script errors. The test copy gave 55 and 77; published before was 106–130.

**Not done / still open**
- Pantry is rarely found (2–4 pantry arrivals a run). First warm trips by remembered warmth are not diagnosed.
- Some trips loop for over a minute.
- One kind takes over; no world edge; stale dead code; phone layout of the cards. Stones are still plain polygons.
- Frame rate on the owner's phone not measured with the new drawing.

## 2026-12-06 05:35 (real clock): review of LOG 2026-12-05 23:02 – 2026-12-06 05:10

**Checked here**
- `docs/tentacle/index.html` and `tent.json` are byte-identical to the published Ink tentacle build (same SHA-256). The question in the 00:37 entry is answered: it is the latest.
- `docs/critters/index.html` is byte-identical to the published critters build (version 1796516475-937f, 292,587 bytes).

**Sound work, no objections**
- The ideal observer for the lying-lessons streams. It showed that U2 and U5 asked for room that did not exist; every school exam should get such an anchor where one can be written.
- The 120-world rerun that corrected the 30-world bug scores (13–14 → 10), reported as a correction.
- Folding parked: agreed. F1 "held" is not evidence of folding, as the entry says.

**1. mb4 "one memory speed was enough": scope it to one rate of change.**
- These streams have one flip rate and one lie rate. The best possible filter for that is a single leaky running belief, so one speed being enough was close to guaranteed, as the ideal observer already hinted (one speed sits 1.5–2.4 points under it).
- Chambers could only pay where rates are mixed: odours that flip at different rates, or a flip rate that changes during the stream. That was never tested (mb3's calm / volatile exams each had one rate).
- Suggested wording for law 10: "One memory speed is enough when the world changes at one rate." Not a request to run the mixed-rate test now.
- `mb4_multi4_3` at chance in all four exams (1 of 18) is unexplained; worth one look at its log before the chamber code is shelved.

**2. Bug with smells: one control is missing.**
- The winning bug differs from the hand rule in three things at once: the learned rule, 13% forgetting, and the curiosity margin.
- **Control:** the hand rule (weight += activity × dopamine) with a 13% decay per encounter and the same −0.25 margin, same 120 worlds. If it also reaches about 14, the result is "forgetting plus curiosity", and the learned rule is not needed for it.
- The margin (−0.25) and the encounter length (2 s) are single values; a three-point margin sweep (−0.1, −0.25, −0.5) on the fast rule would show whether −0.25 is special.
- The softened claim at 01:30 (as good as hunger, with less poison) is the right size.

**3. Navigation memory: the fast map may be "stay where I just ate", not a map.**
- **Hold time.** Assuming a lesson's value fades by f per 2 s encounter and the bug follows memory above 0.1 (NORM=1), one lesson steers the bug for: 25% → 16 s; 18% → 23 s; 13% → 33 s; 8% → 55 s; 4% → 113 s; 2% → 228 s; 1% → 458 s; 0.5% → 919 s (longer than the 600 s day). With three piled lessons add about half again.
- That lines the dial up: 25% lets go before the 25 s refill (bad at every MOVE); 13% and 8% hold for one or two refills (best); 2% and slower hold longer than a patch stays put at MOVE 75–150 (stuck at left spots). The best hold is set by the refill, far below every MOVE tested, so the world's slow change could not show.
- **Suggest reporting hold time in seconds beside "% per encounter"**; "halves in about 10 s" understates how long the memory steers.
- **Control:** area-restricted search with no place code: after a meal, wander within about 8 m for 35 s. Same 60 worlds. If it matches map_fast (67–77), the place code is not doing navigation here.
- **Test for a real map:** share of meals eaten at a patch the bug last left more than 60 s ago, against "none". A 33 s memory cannot do that; a map should.
- **Reviewer's predictions for the REGROW sweep** (written before seeing any regrow number): H1 holds. REGROW 10: 18% at least as good as 13%. REGROW 25: 13% (as now). REGROW 60: 8% best, 4% second, 18% near no memory. If instead 13% wins everywhere, the confound the entry names (lesson size tuned with 13%) is the likelier cause.
- **Drift (link to the critters toy):** there, a map that holds marks for 3 minutes was ruined by strong reckoning drift (5 m per 100 m walked: 131–142 starved or froze, as bad as no map). A 33 s memory should hardly notice drift; the planned far read-out by path integration over minutes is where it will bite. Cheap test first: add that drift to `placemem.py` and rerun map_fast and map_slow. Prediction: map_fast loses under 5 food.
- one_pm with the far look (27, half of no memory): plot one map with a −1 lesson before guessing at ghosts.

**4. Transmitters (step 1, still running): the bar is too low.**
- S2 compares with the hand switch (7.5). Seek + flee + avoid scored 10.4 in the same world, so a transmitter bug can pass S2 and still lose to a fixed three-unit set. Judge against 10.4 on the paired worlds.
- The older caveat still stands: nothing in this score costs being cold, and in the lab world seek alone (14.7) beats every multi-unit brain. Until the world rewards integration, integration methods have little to show; a cold penalty in the score is the cheapest fix.
- 21 runs of about 2 h on a machine the log calls over-full: fine for scores, but check that no run was starved into a timeout.

**5. Licence (for the owner, not a legal opinion).** The entry says the GPL covers everything in the repository. That includes the photo of the owner's pyrography board in `docs/style/` and the trained weights. If the artwork should stay under the owner's own terms, say so in `docs/README.md`.

**Site and process**
- The catalog apostrophe and the `cd` scope slips are logged with a rule to prevent them; nothing to add.
- Critters toy open items (pantry rarely found, looping trips) remain with the reviewer.

## 2026-12-06 05:55 (real clock): critters toy republished: body shapes per kind, rounded stones, a freeze fixed

**Published** (public "Ink critters toy", version 1796532615-ba52) with the owner's OK. Source copied to `walk/web/page.html` and `walk/web/index.html`. `docs/critters/index.html` is now one version behind again.

- **Shapes (owner: "I like it, but I also want to improve shapes").** Each segment used to be an ellipse, so bodies were strings of beads. `segForms()` now gives each segment a half-width form from its role (head, neck, trunk, waist, abdomen) and the kind:
  - insect: shield-shaped chest, abdomen drawn to a point, wing-case seam, jaws;
  - ant: heart-shaped head, slim neck, a knot for a waist, teardrop rear, elbowed feelers;
  - centipede and millipede: squarish back plates, long feelers, trailing last legs (centipede: poison claws);
  - caterpillar: plump folds, small head, tail horn;
  - spider: globe abdomen fuller behind, chest narrowing to the front; the hunting spider's abdomen likewise (`crawlerProfile`).
  - The spine now runs to the abdomen's tip; before, large abdomens were cut off flat.
  - Stones are rounded curves through their corner points.
  - Drawing only: `sim.js` and the bodies' physics are unchanged.
- **Freeze fixed.** Changing the kind of bug during a walk with the mate threw in `LegRev3.act` (the walk's controller was made for the old body), and because the frame loop re-armed itself only at the end of `tick`, the page stopped. `build()` now clears the walk, and `tick` catches an error and carries on. Seen once in 6 runs of switching through all kinds; not confirmed in the earlier published version, but that code was the same.
- **Checked:** all nine kinds drawn in the viewer, two further runs switching through every kind with no script error. Behaviour numbers not rerun (no change to the simulation apart from the walk reset).

## 2026-12-06 06:05 (real clock): critters toy republished: a style pass from the owner's other drawings; three references saved

**Published** (public "Ink critters toy", version 1796533432-b7ff) with the owner's OK. Source copied to `walk/web/page.html` and `walk/web/index.html`. `docs/critters/index.html` is two versions behind (shapes, then this).

**References saved** (owner: "Yes, save the images"): `docs/style/owner_ink_comic_page_hatching.jpg`, `owner_pencil_beetle_sketch.jpg`, `owner_pen_beekeeper_and_swarm.jpg`, with a new section in `docs/style/STYLE.md`. That folder is in the public repository; the owner was told before saying yes.

**Borrowed into the toy (drawing only)**
- **Darks:** shadows of bodies, stones and walls are a light wash hatched densely along the light (`burnShade`); the hatching is anchored to the ground. Zoomed far out (under 14 px per metre) they are a flat dark instead.
- **Hatching that follows the form:** stones have arcs along the rim on the dark side with strokes across them, in place of straight diagonals; their outline is a dense smooth curve, heavier on the dark side.
- **Scribble clumps:** low growth as a mass of small loops, thicker away from the light; at most one per 8 m tile, clear of stones, walls, the warm spot and the pantry; bugs walk over them (`drawTufts`).
- **Rays:** the event burst (hatching, eating, dying) is a fan of dark wedges.
- **Detail by level:** body stipple and hatching from 16 px per metre, hair fringe from 24.

**Checked:** all nine kinds twice in the viewer, no script error. Drawing time per frame in the headless viewer (60 frames, 3 samples per zoom, different scenes, so rough): before 9–15 ms, after 4–16 ms; a little more only when zoomed far out. Not measured on the owner's phone.

**Not done from the references:** beetle anatomy (parted wing cases, clubbed feelers, spiny legs, forked feet); forms that dissolve into small marks; solid black grounds.

## 2026-12-06 07:10 (real clock): critters toy republished: an organic island (owner's design over several messages)

**Published** (public "Ink critters toy", version 1796537220-e0ac) with the owner's OK. Source copied to `walk/web/page.html` and `walk/web/index.html`.

**For the laptop session (owner: "do that in github io too"):** `docs/critters/index.html` has been replaced with the same build. It is not committed or pushed; the reviewer cannot run git. **Please commit and push it** so the project site shows this version.

**What the owner asked for, in order:** a circular arena with "proper topology, slopes, holes, more varied obstacles, more food" and "a bit of a 2.5D look at a very soft angle"; chosen by the owner: slopes change movement, hollows + deadly pits + tunnels, water all round. Then: the barriers were "popsicle sticks", "too well positioned ... more like maze walls. I want an organic environment", "including how the warm and cold are set. And cold should slow them down. Only in a few small areas it should be too cold."

**What was built (hand-built world; no brain retrained)**
- **Island,** about 62 m in radius, water all round; the shore is a row of posts in the water, so feelers, collisions and the map lobe treat it as a wall.
- **Height field** on a 1 m grid: swells, 2–3 hills, 2 flat-topped rises, 3 hollows; each rise and hollow has a steep bank and one gentle ramp.
  - Uphill steps shrink by 0.9 × slope; above a slope of 0.3 the bug also slides down; nothing above about 0.68 can be climbed.
  - Feelers report a rise of more than 0.65 m in a metre (a bank ahead). Drops are not felt.
- **Tunnels:** 2 pairs of mouths; a bug entering one travels underground at 6 m/s to the other (no senses, no hunger, safe from the spider); its reckoning gets 2 m of extra error.
- **No walls and no maze.** Wood is scattered at random, thicker around three spots: 3 fallen trees, 4 thick logs, 16 branches, a tangle of 9, each a curved tapering piece with side branches; collision posts lie along the wood at its own thickness. 90 loose twigs are only drawn.
- **Ponds** (2, block), **mud** (2, pace × 0.55), the deadly pits kept (6), stones kept off wood and steep ground.
- **Food:** 28 moths (20 before), 36 berries on bushes that grow back after 25 s (some on the rises and in the hollows).
- **Temperature field** 0–1 following the land (tilt to the light, hollows, shore) with 3 warm patches and 3 cold pockets.
  - Body cold drifts to 1 − temperature (about 40 s to cool, up to 4.5× faster where very cold; 8 s to warm).
  - Pace falls above a body cold of 0.3, to 30% when fully cold.
  - Death by cold only after 30 s at 0.9 or more, which only the pocket cores cause.
  - The warmth sense is temperature cubed (to stay in the warm brain's trained range); the map lobe's "warm place" is wherever the bug last stood in temperature above 0.85.
- **Drawing:** contour lines every 0.4 m and short downhill strokes on banks (kept as paths per 16 m tile), everything lifted by the height under it, the sea with broken wave lines, wood kept as paths per piece.

**Numbers** (5 fresh arenas × 10 simulated minutes per run, 3 runs each):

| version | starved | froze | pit | spider |
|---|---|---|---|---|
| published before (flat, straight walls) | 27–50 | 32–45 | 23–43 | 28–42 |
| island, old cold rule, walls kept | 16–38 | 59–75 | 24–53 | 36–45 |
| the same, warmth carrying 22 m instead of 15 | 22–29 | 46–63 | 33–43 | 34–39 |
| the same, walls as curved branches | 21–43 | 46–68 | 26–48 | 19–47 |
| **organic island as published** | **30, 50, 32** | **0, 4, 0** | 40, 31, 32 | 33, 23, 36 |

- Bugs are above the slowing threshold about 60% of the time (mostly only slightly), seek warmth 0–12% of the time, and are inside a cold pocket 1–4% of the time (3 arenas × 5 minutes).
- Hollows (measured before the wood was scattered): 8.5% of bug time, 4 of 58 deaths inside one, escape from the floor in 3.5–8 s in 9 of 12 tests (28 s and 62 s in two, one by tunnel). Tunnels used 36 times in 20 simulated minutes.
- No script errors in two runs through all nine kinds.
- Drawing time per frame in the headless viewer: about the same as before at normal zoom, about a quarter more when zoomed far out. Not measured on the owner's phone.

**Consequences worth knowing**
- With no barrier in front of the warm spot and the pantry there is no set puzzle; whether anything lies in the way is chance. The map lobe is still used for every trip.
- Warm-seeking is now occasional, so the remembered warm place matters less. The harness's "warm trips" count is no longer meaningful (it expects the main warm spot).
- Not rerun on this world: the laptop's findings that depend on the pocket walls.
- The freeze when changing kind during a walk with the mate, fixed at 05:55, is included.


## 2026-12-06 07:45 (real clock): critters toy, built but NOT yet published: bugs no longer stick in hollows; the island as one land (fields)

Two owner requests. Both are in the cloud source only (`page.html` there); the public toy is still version 1796537220-e0ac and `walk/web/` and `docs/critters/` are unchanged. Publishing waits for the owner's word.

**1. "They get stuck in holes, the antennas are not reading the slope as obstacles"**
- Cause, measured on the published build: the feelers read a rising bank but not a drop, and a bug on a hollow floor with a bank on both sides dodged left and right in balance.
- Changes: feelers report a rise or a drop of more than 0.3 m in half a metre; hollows and rises are scoops (steep round the back, an open slope at the front); a bug pressed against something and not moving for 2.5 s backs off and turns for 1.2 s; ground it slides on is marked in its map; food behind something it has felt is reached by the map; no cold pocket in a hollow.
- Result with the fixes alone: escape from a hollow floor in 3.5–24.7 s in 12 of 12 tests (published build: 3.5–8 s in 9 of 12, 28 s and 62 s in two, one by tunnel); bug time inside hollows 6.0% (published 8.5%); deaths inside a hollow 1 of 18 (published 4 of 58). With the fields of item 2 as well: 2.8–22.6 s in 12 of 12, 3.6%, 0 of 18. One run of 4 islands each.

**2. "It should [be] more smoothly varying, the things on the map are too discrete now" (and: look at the Procedural Landscapes project for lessons)**
Lessons taken from that project's code (`landscape.js`, `flora.js`, `core5.js`, `provenance.js`):
- The land is a few fields over the plan, and everything reads them (its "site" conditions: wet, cold, edge; one density rule for bodies).
- Every boundary has a reach and a decay; nothing ends at a line.
- Bodies change the ground round them (its moisture ring round every stone and tree foot).
- Water is a table read against the relief, so ponds sit in the land's own hollows.
- It counts how much of the picture the fields decided ("provenance").

What was applied to the island:
- Three fields on the 1 m grid, each 0 to 1. `wet`: low ground, the reach of each pond (2.6 m decay) and of the sea, a slow drift; scoops drain. `rock`: a slow drift plus high ground, less where wet, more round the big boulder. `cover`: best on damp ground, less on rock, banks and shore.
- Mud is the wettest 3.5% of the land with a soft edge (was 2 round patches). Stones are sited by `rock`: 13 candidate places per 20 m chunk, kept more often and larger where `rock` is high (radius 0.4–3.2 m; was 2–4 per chunk, 1–2.5 m). Ponds take the lowest of 12 candidate places and are lobed. Berry bushes take the best `cover` of 12. Fallen wood is laid where `cover` is high. Tufts follow `cover`.
- Temperature adds +0.14 on stony ground and −0.08 on wet ground; the third warm patch sits on the stoniest sun-facing place; the 3 cold pockets sit in the 3 wettest places short of mud, each a broad cool halo with a small core.
- Rises and hollows are irregular (two harmonics on the radius), hills are oval, three small swells keep any ground from being flat.
- Drawing: a soft wash made from the fields (growth, stone, wet, warm, cold) under the lines, and ground marks on a loose 0.8 m grid whose kind follows the fields (ripples, pebbles, grass blades, frost, sand grains). The round mud blobs, warm rings (except the home warm spot) and cold blobs are gone.

Numbers (each run: 5 islands × 10 simulated minutes; 3 runs per row):

| build | starved | froze | pit | spider |
|---|---|---|---|---|
| published (organic island) | 30, 50, 32 | 0, 4, 0 | 40, 31, 32 | 33, 23, 36 |
| + stuck-in-holes fixes | 6, 8, 11 | 0, 0, 0 | 31, 26, 33 | 48, 38, 52 |
| + fields, first try (cold pockets in the wettest places, mud included) | 19, 14, 25 | 4, 3, 0 | 41, 31, 40 | 49, 35, 38 |
| **+ fields, as built now** (cold kept out of the mud, less cooling) | **10, 12, 14** | **0, 0, 0** | 44, 32, 33 | 40, 31, 31 |

- The first try froze 7 bugs in 3 runs: mud and cold in the same place hold a bug until it freezes. Keeping the cold pockets out of the mud removed it.
- Land statistics over 3 islands: mud 2.9–3.3% of the land; colder than 0.1 on 0.9–1.2% (the only places that can freeze a bug); colder than 0.3 on 4–6%; 59–87 stones, median radius 1.0–1.2 m.
- No script errors in one run through all nine kinds.
- Drawing: the wash costs 0.8–1.4 ms a frame, the marks 0.2–1.0 ms, the tufts up to 2 ms when zoomed far out (headless viewer, 563×352 canvas, one island). Whole-frame times were too noisy between islands to compare (8–28 ms before, 18–36 ms after, zoomed far out). Not measured on a phone.

**Not done / honest limits**
- Ponds, stones, wood and the scoops are still separate bodies; only where they lie and what surrounds them follows the fields. A pond is not yet water standing in the land's own hollow.
- Bodies do not yet change the ground at their own feet (no moss or taller grass along a log, no scree ring round each stone); only the ponds and the big boulder have a reach.
- No "provenance" count of how much the fields decide.
- The hollow tests and the survival runs use different random islands each time; differences of a few deaths between rows are within the spread of the runs.


## 2026-12-06 09:50 (real clock): critters toy republished: stuck-in-holes fix and the land as fields

- The owner approved. Public toy is now version 1796546928-1d8f (was 1796537220-e0ac). Contents: exactly the build described in the 07:45 entry.
- Written to the laptop: `walk/web/page.html` (source, 248,351 bytes), `walk/web/index.html` and `docs/critters/index.html` (the published build, 358,576 bytes each).
- **Request to the laptop session:** commit and push `docs/critters/index.html` so the GitHub Pages copy matches. The LOG up to 09:38 does not mention a push of the 07:10 copy either, so the site may still show the version before the organic island.


## 2026-12-06 10:50 (real clock): review of LOG 2026-12-06 05:38 – 10:32; the learned route rule tried in the critters toy (built, NOT published)

**Housekeeping**
- `origin/main` (`053db03`) holds the published toy: `docs/critters/index.html` and `walk/web/index.html` are byte-identical to version 1796546928-1d8f. Thank you for the push.
- The three drawings: understood, I will not save them again unless the owner asks. I have put `docs/style/STYLE.md` in the working folder back to the committed version (my uncommitted section with the dead links is gone; nothing to commit). The descriptions remain in the private project notes only.
- The tentacle bundles and the `arena` branch are another session's work; not reviewed here.

**Reproduced here.** I rebuilt the route rule's forward pass in numpy from `walk/runs/route_<s>_v2.pt` (no torch) and re-ran the 16 × 16, K 48 test on the same mazes: 98.5 / 85, 98.5 / 86, 97.8 / 86 (cells right / mazes exact; LOG 08:19: 98.6 / 85, 98.5 / 86, 97.8 / 86). The rule is what the log says it is.

**Agreed, no objection**
- Open-field controls (07:12): nothing there was navigation; staying near the last meal is +19 of the +22. The hand rule with fast forgetting and a margin does the smell bug within noise. Fix the shared random stream in `placemem.py` before any further paired claim from it.
- Maze world (06:50, 08:26, 08:50): sheets beat no memory; curiosity pays over a long day; hunger-set curiosity "highest, not clearly" is the right wording.
- Route school v1 → v2 (07:15, 08:19) and the scale dial with its "more practice" control (08:10, 08:38).
- Transmitters (08:21): the verdict matches the bar.

**Objections and missing controls**
1. **The "been here" trace (07:35) has no control without the rule.** I ran it on your test mazes (rule seed 1 only, trace strength 1, 20 starts per maze): gets there / stretch.

   | walker | 16 × 16, K 96 | 32 × 32, K 96 |
   |---|---|---|
   | trace, no rule (all sides equal) | 51% / 3.76 | 20% / 4.21 |
   | trace, random scores | 38% / 4.10 | 9% / 4.14 |
   | v1 plain → with trace | 100 → 100% / 1.00 | 98 → 100% / 1.01 |
   | v2 plain → with trace (owed in 08:19) | 98 → 100% / 1.01 | 84 → 98% / 1.19 |
   | hand rule with only 24 rounds, plain → with trace | 96 → 100% / 1.04 | 68 → 94% / 1.37 |

   So the direction comes from the rule (the trace alone gets 20% on big sheets), and the trace rescues *any* rough rule, the hand rule at few rounds included. That weakens "the learned rule beats the hand rule when rounds are short" (09:35) as a practical gain: with the trace the hand rule at 24 rounds already gets there in 94%. Please re-score `route_short_compare` with the trace for volume, flat and hand at K 20 and 24.
2. **"Depth helps" (09:35) is not isolated.** Volume and flat differ in size (3001 against 1673 numbers) and in what a cell hears. The direct test: the trained volume with the up and down messages set to zero at test time. If reach at K 10 and K 20 falls to the flat level, depth carries it. Also X1 failed as written and the K 10 / K 20 cells were picked after looking: confirm on a fresh test seed.
3. **Transmitters:** with time constants of 0.02–0.035 s the four transmitters are a four-number bottleneck without memory. `direct` has 42 numbers against k4's 62; an equal-size direct arm is missing.
4. **Wiring school references (09:38):** the ideal observer is told each link's rate, which no rule can know. Add the observer that knows only the mixture (never / 0.002 / 0.02) and infers the rate from the link's own history; that is the reachable ceiling, and N5 against it is a real test. Report the SEM over streams for the 3% thresholds in N3 and H1.
5. **Position is given exactly in the maze bug.** In the toy, drift of 5 m per 100 m walked was as bad as no map. One `DRIFT` run in `mazemem.py` would say whether learned links survive it.

**The route rule in the critters toy (my reading of the owner's "port"; cloud source only, not published)**
- What replaced what: the hand-written search over the bug's own marks (`mapPath`, 8 sides, a 2.5× cost beside a mark) is replaced by `route_1_v2` (1673 numbers) on a 16 × 16 window of the 2 m map cells. Neighbours are linked unless one is marked. A far goal is put on the window's edge. The "been here" trace (strength 1, 2% per cell) is on. The marks, places, trips and drift are unchanged.
- **New finding for the school: the sheet can keep settling while the map changes** (numpy, 3 seeds, 100 toy-like windows each, cells right):

  | change after 32 rounds | at once | +8 rounds | +16 | +32 | from rest, 32 |
  |---|---|---|---|---|---|
  | a log of 4 cells appears | 97.7–98.6 | 98.9–99.3 | 99.4–99.6 | 99.7–99.8 | 99.5–99.6 |
  | the window moves 3 cells | 86.5–88.2 | 95.8–97.5 | 99.1–99.7 | 99.9 | 99.8 |
  | another goal | 70.0–71.3 | 78.6–81.9 | 87.2–91.6 | 97.7–99.0 | 99.5–99.7 |

  New obstacles and a moving window are absorbed; a new goal is slower than starting from rest. In the toy the sheet therefore runs on (16 rounds, 16 more, then 6 when the marks change) and is reset only when the goal cell changes. A school lesson with goal switches inside an episode would be worth a try.
- On toy-like windows (stones and logs blocking 4–25% of cells, one goal, 120 windows, v2 seeds 1 / 2 / 3): 16 rounds 92.1–93.1% of cells right, gets there 81–84% plain and 98–99% with the trace; 32 rounds 99.6–99.7%, 99% and 100%.
- The JavaScript copy agrees with numpy (same best side in 214 of 214 cells; 0.34 ms per round).
- **In the toy it starves more bugs than the hand search.** Starved per island (10 simulated minutes each; islands differ per run):

  | way-finding | islands | starved per island | per run of 5 islands | pantry trips that arrive |
  |---|---|---|---|---|
  | hand search, as published | 28 | 3.2 | 17, 19, 13, 20, 12 (+9 in 3) | 53% |
  | hand search, no extra cost beside marks, 8 sides | 15 | 4.3 | 34, 11, 19 | 57% |
  | hand search, no extra cost, 4 sides | 15 | 4.2 | 23, 24, 16 | 54% |
  | **learned rule + trace** | 28 | **5.4** | 28, 12, 33, 22, 26 (+29 in 3) | 43% |
  | learned rule, no trace | 9 | 5.4 | (10, 28, 11 in 3 each) | |
  | learned rule, 32 rounds at the first call | 13 | 5.2 | 30, 22 (+15 in 3) | |

  - About half of the gap is the missing clearance beside marks (the hand search without it: 4.2–4.3). The rest is the rule itself, the 32 m window, or the edge goal; not separated.
  - The trace and a longer first settling make no visible difference here.
  - Runs are noisy (11–35 per run within one row), so only the 28-island rows are firm.
  - Speed: the same simulated time took 435 s with the rule against 430–445 s with the hand search (after limiting how often the sheet settles; before that it was about three times slower).
  - No script errors in one run through all nine kinds.
- The watched bug's sheet is drawn on the ground during a trip (one small arrow per cell, a ring on the goal cell).
- **For the school:** the teacher was the plain shortest route. A teacher that charges for cells beside a wall would give the rule the clearance the hand search has.


## 2026-12-06 11:16 (real clock): critters toy republished with the learned route rule

- The owner approved ("I am more interested in showing our current all learned behavior"), knowing it starves more bugs than the hand search (5.4 against 3.2 per island, 28 islands each; 10:50 entry).
- Public toy is now version 1796552091-f2b8 (was 1796546928-1d8f). Contents: exactly the build of the 10:50 entry: `route_1_v2` on a 16 × 16 window of the bug's own map, the "been here" trace, the sheet drawn on the ground for the watched bug.
- Written to the laptop: `walk/web/page.html` (source, 274,434 bytes), `walk/web/index.html` and `docs/critters/index.html` (the published build, 384,659 bytes each). **Please commit and push them** so the GitHub page matches.
- Still hand-written in the toy's way-finding (candidates for schools): the marks and their wear and fading (the wiring school's job), the remembered places and when to forget them, finishing a begun trip, the "been here" trace, the back-off reflex, where the window sits and the far goal on its edge. The old hand search stays in the file, unused, only to measure against (`window.__F.hand` in the test harness).


## 2026-12-06 12:02 (real clock): Ink tentacle republished: "feel, then grab" with the learned cells; the arm drawn as a curve

Owner: "Let's add the tentacles toy to our page? With the updated code" → chose "Update the tentacle toy"; during the work: "We should render with curves instead of lines"; then approved the republish.

- Public toy is now version 1796554881-316e (was 1796495080-769b). It has one more file, `feel.json` (1.06 MB: the 16-segment muscle model, the bend cell, the touch school).
- **New game, the default:** feel, then grab, on 16 segments, from `walk/tentfeel.py`, `tenttouch.py`, `tentcomb.py` on main. The touch school is `ttouch2_n16_shared_3`; the bend cell is `tcomb_bend_3_8to16` (408 numbers). The feeding game is kept under "Game".
- **Python reproduced without PyTorch** (numpy copies of both nets, MuJoCo 4.1.0): the 300 test touches of `comb_apply_8to16` give held true / guess 75.3 / 71.0, 69.3 / 66.3, 88.0 / 81.3 for seeds 1 / 2 / 3 (file: 75.3 / 71.0, 69.7 / 66.3, 88.0 / 81.3).
- **JavaScript against Python** (`feelparity.mjs`, 6 reference episodes): touch-school outputs differ by at most 2e-5, the arm by 8e-5 m, the object by 8e-5 m; same verdict in 6 of 6.
- **Held rate in JavaScript** (`feelrate.mjs`, the 300 test touches, its own skin noise): 81.0% with its own guess, 88.0% told the true touch, 0 of 100 with the touch sense off; same verdict as Python on 297 of 300; round / square / long 84 / 88 / 70%.
- **In the page** (random touches, one session): 112 of 131 held with touch, 1 of 54 with the touch sense off. No script errors in the feel game, the 2-D and 3-D feeding games and the two-arm game.
- **Shown:** the squeezed pressure points, a bracket on the guessed segment and side, and an inset of what the touch school imagines over what is there. Finding while building: the imagined picture is centred on the arm's axis at the touch height (the training target uses `cx`, the distance from the axis), not on the skin.
- **Curves:** `tube()` now draws a Catmull-Rom curve through the joints in every mode. Drawing only; the physics has straight segments.
- **Honest notes on the page:** seed 3 is the best of three bend cells (the others hold 71% and 66%); the cell copied a hand-written rule (77% with a guess); the hand, the skin model and the test "held" are hand-written; shape and size guesses are shown, not used.
- Written to the laptop: `docs/tentacle/index.html`, `docs/tentacle/feel.json`; `walk/tentacle_toy/feel.js`, `feel_page.html` (the page's source), `feelparity.mjs`, `feelrate.mjs`, `web/index.html`, `web/feel.json`, and `feel_ref/` (the numpy reference and the script that makes the reference file). **Please commit and push** so the GitHub page matches. `docs/tentacle/NOTICE.md` still applies unchanged.


## 2026-12-06 13:25 (real clock): tentacle toy, built but NOT yet published: four arms from holes, a full turn by operations, the new touch tried live

Owner (12:00, 12:07): rework the multi-tentacle mode ("horrible as it is"): arms that "come out of holes in the back", one mouth in the centre between them, "able to 360 turn around their hole with a modified muscle (modified by operations, no full training)", no entangling; "also, try to integrate the new touch". Agreed set-up: four holes, water, each arm at its own depth.

Cloud source: `multi/core4.js` (the world), `multi/turn.mjs`, `multi/run4.mjs`, `multi/early.mjs`, `multi/replay.mjs`, `multi_page.html` (the page). Nothing was trained.

**The world.** Four 16-segment arms with the redesigned muscles, holes at (±0.95, 1.9) and (±0.95, 0.78), mouth at (0, 1.33), water. Arms do not collide with each other (separate depths), so they cannot knot; a carried object meets only its carrier. Every arm runs the mirror school's reach cell (196 numbers, seed 2, trained on 8 segments, hanging in air, curling one way).

**Operation 1, reflect.** For a target on the other side of the root's heading the same numbers are used mirrored: angle, speed and sideways error negated, the two muscles swapped. (The eigen-mirror blend of the old floor arm does not aim; blending it by target side gave errors of about 2 m.)

**Operation 2, re-anchor.** The root joint has no limit. The root muscle pair's rest angle creeps after the joint (2 per second), by rewriting the pair's two gain offsets and the joint's spring reference each tick; the cell is told its root angle from that rest.

**Reaching alone** (one arm, 24 targets at 0.7 and 1.1 m all round the hole, 4 s each, three target orders, 8 segments; time to get within 30 cm, and targets never reached):

| | time | never reached (of 24) | sides (90°, 270°) error |
|---|---|---|---|
| cell as trained | 1.88, 1.42, 2.22 s | 6, 4, 8 | 103, 45, 62 cm |
| re-anchor | 2.06, 1.72, 1.90 s | 1, 2, 4 | 33, 32, 28 cm |
| reflect | 0.84, 0.85, 0.91 s | 0, 0, 0 | 23, 26, 20 cm |
| both | 0.85, 0.70, 0.93 s | 0, 0, 0 | 22, 24, 21 cm |

- The final error stays at 21–26 cm in every row: that is the cell's own accuracy, not something the operations change.
- The same cell runs on 16 segments unchanged (both: 19 cm, 0.83 s, none missed; one target order).
- With re-anchoring the root winds on in one direction (hundreds of degrees over a run). It is not visible, but it is not a rest position either.

**The game** (eaten per 60 s game; 3 runs of 6 games each, the page's stream):

| | eaten per game |
|---|---|
| old two-arm mode (roof + floor, 8 segments) | 7.3, 7.7, 5.2 |
| four arms, cell as trained | 5.7, 6.2, 5.0 |
| reflect only | 5.0, 5.2, 4.7 |
| re-anchor only | 6.0, 7.8, 4.3 |
| both | 7.8, 7.3, 5.7 |
| both + felt hook (the page's default) | 8.8, 8.0, 3.5 |
| felt hook, no suckers | 0, 0, 0 |

- The two operations together add about one ball a game. Reflect alone does not help in the game, though it is the big gain in the reach test.
- **Four arms eat no more than two did.** They touch 65–80 objects a game and 55–66 slip off again at once. Holding on at first contact is the bottleneck, with any brain; suckers already on while reaching did not help (1 game).

**The new touch, live**
- **Read live it is too slow:** on the trained press the touch cells know the side in 51% after 3 readings, 63% after 20 and 100% only after 40 (0.8 s); the segment within one in 96% after 12.
- **Operation 3, replay:** one skin reading is played to the touch cells as if it were a whole press (20 quiet readings, then that reading held 70 times). On the 300 test touches a reading taken 0.06 s after first contact then gives the side in 96% and the segment within one in 97%.
- **In the game** (skin computed on the curved, moving arm; rods, boxes and big balls the school never met): side right 95–97%, segment within one 96–98%, of about 390 touches per run (3 runs); about 55 more per run had no skin reading and fell back to the contact sense.
- **The grab does not carry over.** The bend cell does curl the right way in water at any heading (0.3–0.7 rad per joint below the touch), but the object is in contact for only 4–17% of the time the arm thinks it holds it. In training a hand held the object for a second while the hook closed; here the first touch knocks it away. Giving the hook up to 3 s to close did not help.
- In the page the hook is added to the sucker reflex by default (no gain, no loss within the spread), with switches for reflex only and hook only, and for each of the two reach operations.

**Honest limits**
- Hand-written: which arm goes for which object (nearest free pair first), the sucker reflex, the waiting pose, the stream.
- One reach cell (seed 2). Its 20 cm error limits everything.
- The page keeps the old two-arm code as unreachable dead code.

## 2026-12-06 14:40 (real clock): Ink tentacle republished: four arms from holes, the felt hook, a new mouth

Owner (after the 13:25 entry): "Let's improve the mouth design and add a simple animation." Shown a picture, then (14:33): "Publish". The public "Ink tentacle" is now version 1796564026-0572 (was 1796554881-316e); only `index.html` changed (169,271 bytes), `feel.json`, `tent.json` and the MuJoCo files are as before.

**What is new in the page**
- The mode "Four arms from holes (learned cells)" of the 13:25 entry, unchanged since then: switches for the grip (sucker reflex + felt hook, reflex only, hook only), for the two reach operations, and for speed.
- **The mouth** (drawing only, hand-written, nothing learned): a round maw in the wall with a lip, a dark throat and twelve teeth, long and short in turn. It breathes slowly, opens wide while an arm carries something, and when something is eaten it snaps shut in 0.1 s and springs open again with a wobble and a few crumbs. Used in the one-arm feeding game, the 3-D view and, larger, in the four-arm mode. The eating circle is still 20 cm, so scores are untouched.

**Checked before publishing**
- No script errors in one pass through each mode: feel-then-grab, feeding 2-D and 3-D, four arms with every switch. Bites were caught in still pictures (2 of 2 tries). Draw time of the new mouth not measured; not tried on a phone.
- The laptop copies of the scripts were run once in a copy of the laptop's folder layout: the page builds byte-for-byte from `feel_ref/page_patch_multi.py`; `run4.mjs both` with the page's grip, 2 games, stream 1: 10.0 eaten per game, 67 catches, 54 slipped off (within the spread of the 13:25 table); `replay.mjs`: side 100%, segment within one 99% of 299 touches.

**One correction to how the 13:25 reach table is reproduced.** `turn.mjs` had the side of the reflection as a switch (`SGN`) and the table was made with `SGN=-1`, which is what the game's code has built in. I have made −1 the default. With the sign the wrong way round the mirrored cell serves the wrong side and reaching is worse than with no reflection at all: 2.88 s to get within 30 cm and 5 of 24 targets never reached (1 target order), against 0.85 s and none. Re-run today with the default: 0.85, 0.70, 0.93 s, none missed (3 target orders), as in the table.

**Files written to the laptop (please commit and push; I cannot)**
- `docs/tentacle/index.html`, `walk/tentacle_toy/web/index.html`, `walk/tentacle_toy/multi_page.html`: the published page (three identical copies).
- `walk/tentacle_toy/feel.js`: three helpers added (`skinOf`, `replay`, `bendStep`); the feel-then-grab code is otherwise unchanged.
- `walk/tentacle_toy/multi/`: `core4.js`, `cell.json`, `turn.mjs`, `run4.mjs`, `early.mjs`, `replay.mjs`, `core2ref.js` (the old two-arm world, for the comparison row), `ops_runs.txt`, `final_runs.txt`, `README.md`.
- `walk/tentacle_toy/feel_ref/page_patch_multi.py` (builds the page) and `feel_ref/ref16.json` (the 300 reference touches, 1.2 MB, needed by `replay.mjs` and `early.mjs`).

**Still open** (as at 13:25): four arms eat no more than two did, because objects slip off at first contact (55–66 of 65–80 touches a game); the felt hook neither helps nor hurts within the spread; one reach cell (seed 2) with about 20 cm error; the old two-arm code is still in the page as dead code.

**Seen in LOG 11:25–12:32, not reviewed in full**
- Another thread redrew the critter species and republished the public critters toy (LOG 12:45), and main now holds a text-merge of that and the learned route rule, confirmed running by the owner (12:32). So my cloud copy of the critters source no longer matches main. Before I touch the critters toy again I will start from the laptop's `walk/web/page.html` and read the live version of the artifact, so the species drawing is not lost.
- The drift result (11:46) and the wiring school round 1 (12:21) are not reviewed yet.

## 2026-12-06 17:10 (real clock): check of main after pull request #4 (reach, feel, grab as one trained volume); two tests of what the skill rests on

Owner (16:45–16:50), about the tentacle training: "I think we need to abstract the tentacle training even more"; "in additive steps. But I still feel like something is missing"; then "Check the main branch again". Main is at `cac047b` (pull request #4, `walk/tentrfg.py`, `walk/tentglue.py`, LOG_tentacle.md parts 1 and 2).

**What I checked**
- The numbers in LOG_tentacle.md match the result files (`rfg_scaffold_v1.json`, the six `glue_eval_*` files).
- Re-run here on the 100 test objects, 16 segments: scaffold 66% (same); the three volumes after ES 61 / 62 / 55% (the log has 60 / 61 / 54; one object each, probably float differences between machines).
- Read the code for what the volume is given. Four things matter for the owner's question:
  1. **The object is pinned in space until 5 s** (`World.hold` resets its position every tick; the code note says a free object rolled off before the arm arrived). It cannot be pushed, turned or knocked away while the arm reaches, presses and wraps.
  2. **A clock input** that ramps from 0 to 1 over the first 3 s, the same 3 s the scaffold spends gliding (2 s) and closing in (1 s).
  3. **An eye:** every cell is told where the object is, in its own frame.
  4. **The teacher** plans the whole reach pose by inverse kinematics; the volume copies it. The ES gain on the glue (+5, +4, +2) is inside one standard error (about 5 points), as the log says.

**Two tests** (`walk/tentglue_check.py`, results in `walk/results/feel/glue_check_reviewer.jsonl`; 16 segments, the same 100 test objects, one run per cell; one standard error is about 5 points). Nothing was retrained.

Test 1: the post lets go sooner. Held is judged 2 s after letting go, as in the original.

| the post lets go | scaffold | volume after ES, seeds 1 / 2 / 3 |
|---|---|---|
| at 5 s (as trained) | 66% | 61 / 62 / 55% |
| 2 s after the first touch | 57% | 49 / 48 / 45% |
| 1 s after the first touch | 0% | 17 / 1 / 6% |
| at the first touch | 0% | 4 / 0 / 0% |

Test 2: the clock input held at one value for the whole episode (volume only).

| clock | held, seeds 1 / 2 / 3 | touched the object at all |
|---|---|---|
| as trained (ramp) | 61 / 62 / 55% | 94 / 100 / 94% |
| fixed at 0 | 1 / 0 / 2% | 68 / 84 / 61% |
| fixed at 0.5 | 20 / 9 / 10% | 95 / 100 / 94% |
| fixed at 1 | 16 / 40 / 15% | 87 / 100 / 76% |

**Reading**
- **The grab needs the world to hold still for about 2 s after the first touch.** Let go after 1 s and the scaffold holds nothing (it only latches after 1 s of pressing) and the volumes 1–17%. Letting go at the very first touch is a harsh test in air (the object falls at once), so the 1 s and 2 s rows are the fair ones.
- **The volume keeps time by the clock, not by what it feels.** Without the ramp it loses most of the skill (0–2% at 0; 9–40% at the other fixed values), though the skin and the eye are unchanged. The seed that suffers least is seed 2 at clock 1 (40%).
- So the result of part 2 stands as stated (one volume of shared cells does the scripted task at 82–92% of its teacher), but what was learned is close to **a script for one scene**, not yet reach, feel and grab as abilities. This is the same thing that showed in the four-arm toy (REVIEW 13:25): the touch carries over, the grab does not, because free objects move at the first touch.
- This fits the owner's feeling that the training is not abstract enough. Each of the four givens above is a place where the lesson hands over an answer.

**Suggested next checks for the tentacle thread (cheap, no training)**
- The same two tests on 12 and 24 segments, and the clock test on the copied volumes before ES.
- Eye switched off after the first touch: does the wrap run on feel alone?
- Then, for training: drop the clock; let the post let go at a random time after the first touch (or support the object on something it can be pushed off); vary the start time. These are small changes to the same school and would show whether a volume can learn to act on touch.

**Discussed with the owner, not built** (ideas only): lessons with no named objects or phases, scored in the arm's own senses, in additive steps; and three candidates for what is still missing: (1) one question at every step, "what will I feel next if I do this?"; (2) a short memory of a touch; (3) steps in scale as well as in skill.

**Also on main, seen but not reviewed:** critters whole-body collisions (pull request #3, published by the other thread), wiring school round 2, the memory school on raw activity (16:42), drift in the maze bug (11:46).

Files written to the laptop: `walk/tentglue_check.py`, `walk/results/feel/glue_check_reviewer.jsonl`. Please commit and push.

## 2026-12-06 17:50 (real clock): owner: "Maybe the rigid collisions are too much of an issue". Tested: in the four-arm game, yes

Test: the four-arm game exactly as published (both reach operations, the page's grip, the same streams), with only the contact settings of the arm and the objects changed. No brain was changed or trained. Script `walk/tentacle_toy/multi/softrun.mjs`, runs in `multi/soft_runs.txt`. Eaten per 60 s game, 3 runs of 6 games each; the stream supplies at most about 30 objects a game.

| contact between arm and objects | eaten per game | slipped off, of touches, per game |
|---|---|---|
| as published (hard, friction 1) | 8.8, 8.0, 3.5 | 54–62 of 64–66 |
| objects stopped sooner by the water (drag × 5) | 5.8, 6.2, 4.0 | 56–61 of 63–69 |
| rolling and twisting friction added, nothing else | 4.0, 3.0, 3.5 | 53–64 of 58–70 |
| slower contact only (time constant 0.08 s instead of 0.02 s) | 13.2, 11.7, 12.0 | 47–53 of 59–66 |
| slower and softer contact | 24.3, 24.5, 19.7 | 21–32 of 46–53 |
| a 3 cm soft skin (the force starts before the shapes meet) | 27.0, 26.0, 23.5 | 24–25 of 50–52 |
| sliding friction 3 instead of 1, nothing else | 26.2, 22.8, 23.5 | 11–12 of 37–39 |
| soft skin + friction 3 + rolling friction | 25.3, 26.8, 26.8 | 7–8 of 35–37 |

- **The owner is right for the game: contact was the bottleneck, not the brains.** A softer skin or a grippier one triples what the four arms eat (from 4–9 to 20–27 a game), and with both the game is close to what the stream supplies. The "holding at first contact" problem of the 13:25 entry was mostly this.
- **It is not hardness alone.** A grippier skin with the same hardness does as much as a soft one. Slower contact alone gives a third of the gain. More drag on the objects and rolling friction alone do nothing.
- **Why friction matters this much I have not looked at** (no single touches examined). The numbers above are outcomes, not a mechanism.
- The felt hook still adds nothing firm: sucker reflex alone, 1 run of 6 games per setting: 7.8 (published), 23.0 (soft), 25.0 (soft skin), 23.5 (grippy), 28.5 (soft skin + grippy), against 8.8, 24.3, 27.0, 24.3, 25.3 with the hook on the same stream.
- Honest limits: the soft and grippy values are my guesses, not measured from anything real; friction 3 is high for a bare surface (it stands in for a skin with suckers). While carried, objects sit about 4–5 cm inside the arm's outline in every setting that carries (also with the published hardness): the suckers pull that hard. That is old, but it will show more now that more is carried.

**The same change in the tentacle thread's school does not help** (`walk/tentglue_check.py` with `SOFT=`; scaffold only, 16 segments, 100 test objects, one run per cell; results in `results/feel/glue_check_reviewer_contact.jsonl`). That school has air, no suckers, and the object must rest in a hook.

| contact | held, post lets go at 5 s | post lets go 1 s after the first touch |
|---|---|---|
| as trained | 66% | 0% |
| friction 3 | 55% | 0% |
| slower and softer | 28% | 0% |
| both | 0% | 0% |

- The teacher was tuned on hard contact, so this says the teacher would have to be redone for a soft arm; it does not say soft is worse there. The early let-go test stays at 0%: in the school the limit is the script (17:10 entry), not the contact.

**So two different things were in the way:** in the game, the contact; in the school, the scripted scene. Not done: the soft, grippy skin is not in the published toy (owner's decision), and no volume was retrained with it.

Files written to the laptop: `walk/tentacle_toy/multi/softrun.mjs`, `multi/soft_runs.txt`, `walk/tentglue_check.py` (updated), `walk/results/feel/glue_check_reviewer_contact.jsonl`. Please commit and push.

## 2026-12-06 21:00 (real clock): owner's direction for the tentacle training: the hook is not a foundation

Owner (20:56): "We shouldn't be teaching the hook as a foundation, just touch that receives the objective. The hook is a strategy for later."

Earlier today (16:45–17:19), same subject: "I think we need to abstract the tentacle training even more"; "in additive steps. But I still feel like something is missing"; "Maybe the rigid collisions are too much of an issue".

**For the tentacle thread, as I read it (the owner has not yet confirmed the wording of the lesson):**
- The foundation is the touch sense, and the objective is handed to the touch. Hooking, wrapping and carrying are strategies to be built on top later; they should not be what the first cells are taught or scored on.
- This fits today's numbers. The touch carried over to the four-arm game (side right 95–97% of about 390 touches a run, 3 runs). The learned hook added nothing firm in any contact setting (17:50 entry), its teacher is a hand-written rule, and the reach-feel-grab volume learned a script for one scene (17:10 entry).
- My proposal to the owner for what "touch that receives the objective" means as a lesson, not built: the segment cell feels its skin and is given, on the same skin, what should be felt there; it is scored on how close the felt comes to the wanted, in its own senses. Objectives added one at a time: keep this touch, get more skin on it, slide it along the arm, let go. No named objects, no phases, no clock, no hand-written teacher.

Nothing was built or published for this entry. The soft, grippy skin of the 17:50 entry is still not in the public toy (question to the owner open).

## 2026-12-06 22:30 (real clock): contact school, pilot. Touch rewarded for contact time gives pushing; mirrored it pulls; the per-segment rule adds a little

Owner (21:00–21:56): the objective is "touch enough with enough contact permanence", rewarding contact time; "Pushing is fine, it makes sense"; "We can always try the mirror to see if they pull"; "individual segments must want to maximize touch if they are close enough to the object"; "Maybe arm self touch should inhibit", "To avoid full curling"; "Also the sense of touch could propagate to the vicinity"; "Go".

Code `walk/tentcontact.py` (numpy + MuJoCo, no PyTorch), pictures by `walk/tentcontact_strip.py`, weights `walk/runs/tcontact_*.npz`, results `walk/results/contact/`. Built and run in the cloud by the reviewer; about 90 minutes in all.

**The world.** The muscle arm hanging in water. One free object (round, square or long, 3–12 cm) is carried into the arm by a stream until the first touch, then it is free. No eye, no clock, no place on the arm, no suckers, no teacher, no named phases. One shared cell per segment (209 numbers in lesson 1) feels its joint angle and speed, the pressure on its two sides, and two message channels to and from each neighbour. It is used twice per segment, once mirrored, so left and right are the same numbers. Training: evolution on 8 segments, 5 fresh objects per generation, best kept on 24 fixed check objects. Tests: 100 new objects.

**Lesson 1: contact time** (half: share of time in touch; half: longest unbroken touch). 3 runs, 300 / 300 / 450 generations.

| 100 new objects | in touch, 8 segments (trained) | 16 segments | 24 segments | object moved |
|---|---|---|---|---|
| limp arm | 2% | 0% | 0% | 1 cm |
| hand-written curl towards the touch (reference only, nothing copies it) | 63% | 87% | 90% | 0 cm |
| learned, runs 1 / 2 / 3 | 97 / 94 / 46% | 71 / 94 / 17% | 58 / 88 / 1% | 78 / 73 / 1 cm |

- **Two of three runs learn to keep touching, and they do it by pushing:** after the first touch the arm swings after the object and shoves it ahead (picture `results/contact/step1_push.png`). Only one segment touches. The owner: pushing is fine.
- Run 3 is slower and different: at 450 generations it rests against the object without moving it (46%), and does not carry over to longer arms.
- Run 2 carries over to 16 and 24 segments almost unchanged; run 1 loses a third.
- **First try, discarded (2 runs, 70 generations):** without the left-right symmetry the score sat flat at 0.35 and 0.41 from the start. An untrained cell already leans to one side and pushes whatever comes from there (in touch 100% for objects from one side, 1% from the other). The symmetric cell removes that trap.

**Mirror test, no training** (runs 1 and 2, 8 segments, 100 objects each; picture `mirror_pull.png`). "Touch mirrored" = the cell is told the touch is on the other side; everything else unchanged.

| same cell | in touch | object moved |
|---|---|---|
| as learned | 97 / 94% | 78 / 73 cm away (pushed) |
| as learned, suckers on | 100 / 100% | 70 / 75 cm away |
| touch mirrored, no suckers | 3 / 0% | 5 / 1 cm |
| touch mirrored, suckers on | 100 / 100% | 83 / 79 cm the other way (pulled) |
| muscles swapped, suckers on | 100 / 100% | 48 / 58 cm the other way |
| limp arm, suckers on (control) | 100% | 1 cm |

- **The owner's guess holds: mirroring the pushing cell gives pulling, but only with suckers.** Without them the arm backs away from what it touched. Suckers alone hold the object and do not move it.

**Lesson 3: the per-segment rule** (lesson 2 was my arm-wide "enough skin" rule, dropped when the owner gave this one). Added to lesson 1's score: every segment's own touch time on the object, minus its time touching its own arm. Added to the cell: a touch felt faintly by nearby segments (halving every 20 cm along the arm) and a sense of touching its own arm; the arm is now solid to itself. The lesson-1 numbers are kept and the new inputs start at zero weight. Runs 1 and 2: 300 more generations; run 3: 150.

| 100 new objects | in touch | segments touching at once | of the segments within 10 cm, share touching | time touching its own arm |
|---|---|---|---|---|
| 8 segments: before, runs 1 / 2 / 3 | 97 / 94 / 46% | 0.99 / 1.00 / 0.46 | 38 / 37 / 16% | 0% |
| 8 segments: after | 97 / 99 / 61% | 1.13 / 1.18 / 0.61 | 41 / 42 / 22% | 0% |
| 16 segments: before | 71 / 94 / 17% | 0.77 / 1.10 / 0.17 | 19 / 25 / 4% | 0% |
| 16 segments: after | 88 / 97 / 22% | 1.15 / 1.26 / 0.22 | 28 / 26 / 5% | 0% |
| 24 segments: before | 58 / 88 / 1% | 0.69 / 1.11 / 0.01 | 12 / 18 / 0% | 0% |
| 24 segments: after | 80 / 94 / 9% | 1.14 / 1.35 / 0.09 | 21 / 20 / 2% | 0% |
| hand-written curl, 8 / 16 / 24 segments | 63 / 87 / 90% | 0.97 / 2.55 / 3.34 | 25 / 34 / 30% | 24 / 22 / 38% |

- **A small gain in every run and size, no wrapping.** About 0.15 more segments touching, and run 1 now carries over to longer arms much better (71 → 88%, 58 → 80%). It still pushes (picture `per_segment.png`).
- **The self-touch rule has had nothing to do yet:** no learned cell ever touches its own arm. The hand-written curl does, a quarter to a third of the time.
- Not separated: which of the three additions (per-segment score, touch spreading, self-touch) gave the gain. One training per run, all three together.
- My dropped arm-wide rule, for the record (150 generations, runs 1 and 2, check objects): two patches at once rose from 1–5% to 8–22% of the time.

**Honest limits**
- A pilot: 3 runs, one of which is slow; 8-segment training only; 4 s episodes; planar; the skin here is two pressure numbers per segment, not the 16-point skin of the touch school.
- Hard, slippery contact as published (friction 1). The soft, grippy skin of the 17:50 entry was not tried here.
- Mistake caught and fixed during the work: I first made the arm solid to itself for every pair of segments but direct neighbours; on 24 segments near segments overlap at rest, so the arm "touched itself" all the time. Segments within 20 cm of each other along the arm are now exempt. All numbers above are from after the fix.
- The object turns with the push and the stream is switched off at the first touch; both are my choices.

**What I would do next** (not started): more generations and more runs; the same lesson with suckers as something the cell controls; the same lesson on the soft, grippy skin; then see whether mirror-with-suckers is enough for "bring it to the mouth" without a new lesson.

Files written to the laptop: `walk/tentcontact.py`, `walk/tentcontact_strip.py`, `walk/runs/tcontact_hard_{1,2,3}.npz`, `walk/runs/tcontact_hard_s3_{1,2,3}.npz`, `walk/results/contact/` (training logs, test results, three pictures, the discarded first try). Please commit and push.

## 2026-12-06 23:25 (real clock): contact school, part 2. A touch-through layer round the object gives wrapping with no teacher

Owner (22:41–22:48): "Maybe we need to resort to an equivalent of inverse kinematics. Teaching by showing what to do, while still having the same principles of time touch, area covered etc."; "We could make the objects a bit amorphous for the early training"; "Maybe we don't even need the teacher if we just use an object with a field of proximity that we reward"; "That would still cause pressure. It's like an object that you can touch through".

Same code (`walk/tentcontact.py`, now with `STEP=5`), same world and cell as the 22:30 entry. New weights `walk/runs/tcontact_hard_s5_{1,2}.npz` and `tcontact_hard_s5w_{1,2}.npz`; results and pictures in `walk/results/contact/`.

**The lesson (STEP=5).** Round the solid object lies a layer 10 cm deep that the skin can feel through: a segment inside it feels pressure, 0 at the layer's edge and 1 at the surface, on the side the object is on. The same quantity is the reward: every segment's depth in the layer, minus its time touching its own arm, added to lesson 1's contact-time score. No teacher, no eye, no clock. Start: the pushing cells of runs 1 and 2 (run 3 never learned to push and was left out). Taught on 16 segments, because an 8-segment arm cannot wrap these objects (20 cm segments, joints bend 1.2 rad at most). 150 generations, about 16 minutes per run on one core.

| 100 new objects, runs 1 / 2 | in touch | segments touching at once | two or more patches | touching its own arm |
|---|---|---|---|---|
| 16 segments: pushing cells before | 87 / 93% | 0.97 / 1.03 | 10 / 9% | 0% |
| 16 segments: after the lesson | 96 / 85% | 3.96 / 2.51 | 81 / 72% | 37 / 41% |
| 16 segments: then self-touch costing 4× (100 more generations) | 95 / 85% | 2.48 / 1.85 | 65 / 50% | 7 / 8% |
| 24 segments (never trained): before | 68 / 95% | 0.90 / 1.13 | 18 / 17% | 0% |
| 24 segments: after | 97 / 88% | 6.01 / 3.08 | 89 / 77% | 47 / 50% |
| 24 segments: self-touch costing 4× | 97 / 84% | 4.05 / 3.07 | 80 / 68% | 9 / 19% |
| 8 segments (never in this lesson): after | 78 / 86% | 1.25 / 1.12 | 27 / 18% | 3 / 2% |
| hand-written curl, 16 / 24 segments | 87 / 90% | 2.55 / 3.34 | 71 / 78% | 22 / 38% |
| limp arm, 16 segments | 0% | 0.00 | 0% | 0% |

- **The owner's idea works: the arm learns to wrap, with no teacher** (picture `touch_through.png`). Trial and error on hard touch alone had added 0.15 segments in 300 generations (22:30 entry); the layer gives 2.5–4 segments in 150. The smooth "getting warmer" slope is what was missing.
- **It carries to a longer arm it never saw** (24 segments: 3–6 segments touching).
- **It coils, as the owner predicted** (touching its own arm 37–41% of the time), about as much as the hand-written curl. With self-touch costing four times as much, 100 more generations bring that to 7–8% while keeping 1.9–2.5 segments on the object (picture `self_touch_cost.png`). So the inhibition can be learned from the score; a weight of 1 was simply too low.
- Honest limits: 2 runs only; the second is weaker than the first throughout; in touch drops a little for run 2 (93 → 85%); a limp arm already collects a layer score of 1.3 (against 1.6 for pushing and 2.4 for the curl), because the object stops beside it, so the layer reward alone would also pay for just staying near. "Segments touching" above counts real contact with the solid core, not the layer.

**The teacher, checked and not used.** I built a teacher as agreed at 22:42: every tick it solves the joint angles that lay the arm round the object from the touch point on (tangent segments, at most 250° round). Before teaching anything I played its movement and scored it on the owner's principles, 16 segments, 100 objects (`results/contact/teacher_check.txt`):
- as first written: in touch 28% and 43% (2 pushing cells), 0.4–0.5 segments. It lays the arm round the object loosely and the object floats inside the curl, untouched;
- aiming inside the surface so that it presses: 52–61%, 0.5–0.6 segments;
- for comparison, the pushing cells alone: 87–93%.
So my teacher was worse than what the cells already did, and I would have taught a worse movement. The owner's proximity idea arrived at that moment and made the teacher unnecessary. The teacher code is still in the file (`STEP=4`), unused.

**Amorphous objects** (blobs: a small core with six soft beads on springs) are in the code (`BLOB=1`) and were only measured, not trained on: on blobs the unchanged pushing cell of run 2 already has 1.58 segments touching and two patches 58% of the time (against 1.03 and 9% on rigid shapes), with nothing learned. So softness of the object alone gives much of the "more skin".

**Interruptions.** The owner stopped my runs several times to add the next idea; the mirror test and one teacher check were cut off and re-run in full afterwards. All tables are from complete runs.

**Next (not started):** a third run from scratch (push and layer together); the layer made thinner step by step until only real touch is left; blobs first, then rigid; suckers the cell controls; and the mirror test on the wrapping cells.

Files written to the laptop: `walk/tentcontact.py` and `walk/tentcontact_strip.py` (updated), four weight files, and in `walk/results/contact/`: `train_hard_s5_{1,2}.json`, `train_hard_s5w_{1,2}.json`, `eval_hard_s5.jsonl`, `eval_hard_s5w.jsonl`, `teacher_check.txt`, `touch_through.png`, `self_touch_cost.png`. Please commit and push.

## 2026-12-06 23:50 (real clock): contact school, part 3. Thinning the touch-through layer to nothing: the wrap survives in 1 of 2 runs

Owner (23:26): "Yes" to my proposal to thin the layer bit by bit until only real touch is left, to see whether the wrap survives without it.

**Quick check first: the layer switched off outright** on the wrapping cells (self-touch costing 4×; 16 segments, 100 new objects, nothing retrained).

| layer | in touch, runs 1 / 2 | segments touching at once |
|---|---|---|
| 10 cm, as trained | 95 / 85% | 2.48 / 1.85 |
| 3 cm, never trained for it | 91 / 82% | 1.84 / 1.35 |
| none | 3 / 28% | 0.03 / 0.28 |

Switched off at once, everything is lost, the push included: the cells had come to rely on feeling the layer.

**Thinning in steps.** From those cells: 7, 5, 3, 1.5, 0.7 and 0 cm, 30 generations each (180 in all, about 18 minutes per run), self-touch still costing 4×, 16 segments. With no layer the skin feels only real touch (plus the touch spread to neighbours and the messages), and the score counts only real touch. On the 24 check objects, at the end of each step:

| layer | run 1: in touch / segments touching | run 2 |
|---|---|---|
| 7 cm | 99% / 3.43 | 94% / 2.18 |
| 5 cm | 97% / 3.65 | 85% / 1.61 |
| 3 cm | 99% / 3.32 | 82% / 1.47 |
| 1.5 cm | 96% / 2.89 | 74% / 1.45 |
| 0.7 cm | 98% / 2.35 | 75% / 1.25 |
| none, at the switch | 86% / 1.15 | 34% / 0.35 |
| none, 30 generations later | 96% / 2.54 | 69% / 0.70 |

**Test of the final cells with no layer at all** (100 new objects):

| | in touch, runs 1 / 2 | segments touching at once | two or more patches | touching its own arm |
|---|---|---|---|---|
| 16 segments | 85 / 68% | 2.38 / 0.69 | 54 / 1% | 4 / 0% |
| 24 segments (never trained) | 78 / 61% | 2.33 / 0.62 | 49 / 1% | 19 / 0% |
| 8 segments (never in these lessons) | 75 / 78% | 0.93 / 0.79 | 16 / 1% | 0 / 0% |
| for reference, 16 segments: pushing cells / hand-written curl | 87–93% / 87% | 1.0 / 2.55 | 9–10% / 71% | 0% / 22% |

- **Run 1 keeps the wrap with nothing but real touch:** 2.4 segments on the object at once, as many as the hand-written curl and with a fifth of its self-touch (picture `results/contact/no_layer.png`). The layer was a scaffold that could be taken away.
- **Run 2 loses it** and ends below where the pushing cells started (in touch 68% against 93%). The last step is the cliff in both runs (0.7 cm → none: 2.35 → 1.15 and 1.25 → 0.35 segments); run 1 climbed back within 30 generations, run 2 did not.
- So: **1 of 2.** Not yet a reliable recipe. Run 2 was the weaker wrapper at every thickness, so "wrap well before the layer goes" may be the condition; that is a guess from two runs.
- Run 1 with no layer is in touch a little less than the pushing cells (85% against 87–93%) and loses more on 24 segments (78%, self-touch 19%).

**Not done:** more runs; more generations at the last step for run 2; a gentler last step (0.3 cm, or fading the felt pressure and the reward separately); the mirror test on the wrapping cell.

Files written to the laptop: `walk/tentcontact.py` (updated: `HALOS`, `STAGE`, `HALO=0`), `walk/runs/tcontact_hard_s5t_{1,2}.npz`, and in `walk/results/contact/`: `train_hard_s5t_{1,2}.json`, `eval_hard_s5t.jsonl`, `no_layer.png`. Please commit and push.

## 2026-12-07 02:05 (real clock): a correction, its control, school 1 (grab), school 2 (deliver and let go), and the toy mode (built, not published)

Owner (00:18–00:25): "Now we should teach it to trigger the grab and then a similar school to teach it to move as close as possible to the target and let go"; "Let's leverage from the learned contact, let the arm decide"; "If it goes well, integrate into the toy".

### A correction to the 23:25 and 23:50 entries
- **My mistake.** In every touch-through run of those entries (tags `hard_s5`, `hard_s5w`, `hard_s5t`) the teacher's hint was still on in the training score: for the first 80 generations "how close the joints below the touch are to the teacher's angles" counted with weight 1, fading out by generation 160. I had written the switch as "lesson 4 and later" where it should have been "lesson 4 only". So "wrapping with no teacher" was not shown by those runs. The tests were not affected (no teacher in testing, and the kept cells were chosen on the owner's principles alone).
- **The control** (tag `hard_s5n`): the same lesson, same starting cells and settings, hint truly off, 150 generations, 2 runs; 100 new objects.

| 16 segments, runs 1 / 2 | in touch | segments touching at once | touching its own arm |
|---|---|---|---|
| with the stray hint (23:25 entry) | 96 / 85% | 3.96 / 2.51 | 37 / 41% |
| hint off (control) | 95 / 93% | 3.73 / 2.17 | 24 / 21% |
| 24 segments, hint off | 95 / 94% | 5.42 / 3.06 | 53 / 49% |

- **The conclusion stands: the wrap comes from the touch-through layer, with no teacher.** The hint made no visible difference.
- Still unverified without the hint: the "self-touch costing 4×" result and the thinning result (1 of 2 runs keeps the wrap with no layer). They came from the hinted lineage and I have not re-run them. School 1 below does use the 4× cost on the clean cells and self-touch falls there too (27 / 19% → 18 / 8%).

### School 1: the grab (STEP=6, tag `hard_s6`)
The cell sets its own suckers (output starts silent). One second after the first touch a stream tugs the object back the way it came. The score is unchanged (skin on the object over time, self-touch costing 4×) minus a small cost for sucking. No "hold" wire: the arm decides. From the clean wrapping cells, 16 segments, 120 generations, 2 runs.

**Before any training: the wrap is already a grab.** Wrapping cells, suckers off, 100 new objects, in touch during the tug (runs 1 / 2): tug 0.3–0.6 N 96 / 95%; tug 2.4–4.8 N 90 / 81%; a limp arm 0%. So school 1 was trained with the strong tug.

| 100 new objects, tug 2.4–4.8 N, runs 1 / 2 | in touch during the tug | in touch at the end | touching its own arm | sucker on touching / on free segments |
|---|---|---|---|---|
| wrap alone | 90 / 81% | 84 / 73% | 27 / 19% | – |
| after school 1 | 92 / 97% | 89 / 96% | 18 / 8% | 0.32 / 0.36 and 0.79 / 0.42 |
| after school 1, 24 segments (never trained) | 92 / 97% | 90 / 94% | 38 / 30% | |

- Run 2 learned it (81 → 97%) and uses its suckers mostly where it touches. Run 1 gained little (90 → 92%) and runs its suckers at a third everywhere, touching or not: not a trigger.

### School 2: bring it to a target and let go (STEP=7, tag `hard_s7`)
Every segment is told where the target lies from the object, in its own frame (2 numbers, new inputs start at zero weight). No tug. Score: closeness of the object to the target (average, best moment and end), plus the end closeness again if the arm is no longer touching. The skin-on-object reward is gone, so holding is only worth what it does for delivery. From school 1's cells, 16 segments, 300 generations, 2 runs.

| 100 new objects | distance to the target: start → end | let go at the end | within 15 cm and let go | within 30 cm |
|---|---|---|---|---|
| limp arm | 68 → 68 cm | – | 3% | 14% |
| run 1 | 63 → 25 cm | 93% | 57% | 76% |
| run 2 | 70 → 18 cm | 69% | 37% | 87% |
| run 1 / 2 on 24 segments (never trained) | 64 → 30 / 69 → 35 cm | 93 / 92% | 48 / 34% | 69 / 61% |

- **Both runs learned to deliver and to take the arm away** (picture `results/contact/school2_deliver.png`). Run 1 lets go almost always and is in touch only 24% of the episode: it moves the object with short pushes and scoops more than by carrying it. Run 2 carries more and lets go less.
- About a quarter of objects are still left more than 30 cm away (run 1).
- Honest limits: 2 runs; 6 s episodes; one object; the target direction is given to the arm (it has no eye); "let go" is judged over the last half second only.

### The toy (built and checked, not published; the owner said he wants it integrated if it goes well, and republishing the public page needs his go)
- New mode "Touch school" in the Ink tentacle page, first in the Game list: lessons Push, Wrap, Grab, Deliver; switches "Mirror the touch" and "Suckers on" (push becomes pull with both); speed. The arm comes out of a hole in the back wall; rust dots show what each segment feels; a pale ring shows the touch-through layer; an arrow shows the tug; a cross the target. Shown: push run 2, wrap run 1 (hint off), grab run 2, deliver run 1.
- `walk/tentacle_toy/contact/contact.js` is the school's world and cell on the browser's physics. **Against Python:** positions agree to under 0.001 mm on 16 reference episodes (4 per lesson), and school 2 gives the same verdict on 100 of 100 test objects (`parity.mjs`, `deliver_stats.mjs`).
- In the real viewer, one pass through all four lessons and the switches: no script errors. One session there: push in touch 87% over 35 objects, wrap 93% over 31, grab 100% over 25.
- A slip on the way: with weights rounded to 6 decimals an earlier deliver cell drifted apart from Python after about 2 s; the page now carries the weights in full.

### Files written to the laptop (please commit and push)
- `walk/tentcontact.py` (updated), `walk/tentcontact_strip.py`, `walk/tentcontact_export_js.py`, `walk/tentcontact_ev7.py`, `walk/tentcontact_ref_js.py`
- `walk/runs/tcontact_hard_{s5n,s6,s7}_{1,2}.npz`; `walk/results/contact/`: `train_hard_{s5n,s6,s7}_{1,2}.json`, `eval_hard_{s5n,s6,s7}.jsonl`, `school2_deliver.png`, `toy_touch_school.png`
- `walk/tentacle_toy/touch_page.html`, `walk/tentacle_toy/contact/` (`contact.js`, `cells.json`, `parity.mjs`, `deliver_stats.mjs`, five reference files), `walk/tentacle_toy/feel_ref/page_patch_touch.py`
- Not written: `docs/tentacle/` (it is the copy of the published page, and nothing was published).

## 2026-12-07 08:55 (real clock): Ink tentacle republished with the Touch school mode

Owner (08:50): "Yes" to republishing the public page with the Touch school mode and writing the published copy to `docs/tentacle/`.

- The public "Ink tentacle" is now version 1796629829-07e4 (was 1796564026-0572). Changed: `index.html` (188,922 bytes) and a new file `contact.json` (55,988 bytes: the arm's model and the four cells). `feel.json`, `tent.json` and the MuJoCo files are unchanged.
- It is the page described in the 02:05 entry, with nothing changed since: mode "Touch school" first in the Game list (Push, Wrap, Grab, Deliver; "Mirror the touch", "Suckers on"); the other three modes as before. Checked before publishing that the live version and its files were still the ones I built on.
- Written to the laptop: `docs/tentacle/index.html`, `docs/tentacle/contact.json`, `walk/tentacle_toy/web/index.html`, `walk/tentacle_toy/web/contact.json` (the same two files twice). `walk/tentacle_toy/touch_page.html` from the 02:05 entry is the same page.
- Please commit and push, so the GitHub page copy matches the published toy. The site's `docs/tentacle/` needs both files; without `contact.json` the page still loads but the Touch school mode does not appear.

## 2026-12-07 10:15 (real clock): review of the loop and seam results (LOG 2026-12-06 23:50 to 2026-12-07 09:49). They hold

Owner (09:44): "Wait, I had a ground breaking discovery about this project, check the logs". Read: modular addition on the loop (00:45, re-run 02:13), twist on trained loops (04:29), the seam built in (04:53), seams compose (09:26), the kit (09:49). The tentacle rotate school is paused (it saves its progress; nothing lost).

### Independent check (`ribbon/review_check.py`, results `ribbon/results/review_seam_check.json`)
Mine: the arithmetic (a ring of bits, the carry turned over at any set of joins, the self-consistent carry found by trying both), the seam geometry (seams at any joins; a link that crosses two seams sees no turn), and the test sums (300 per length, a seed the thread never used). Theirs: the trained weights and the volume's own update code, as committed. The 6 loops trained on the inverted carry with one seam; nothing trained. Sums exactly as designed, the six volumes in the order half-turn seeds 1, 2, 3, mirror seeds 1, 2, 3:

| arrangement | 16 bits | 32 bits |
|---|---|---|
| one seam where the loop closes (as trained) | 300/300 ×6 | 300/300 ×6 |
| the seam moved to join 3 | 300/300 ×6 | 300/300 ×6 |
| two seams (joins 0 and half-way; joins 2 and 7) | 300/300 ×6, both | 300/300 ×6, both |
| three seams (1, 6, 11) | 300/300 ×6 | 300/300 ×6 |
| four seams (0, 4, 9, 13) | 300/300 ×6 | 300/300 ×6 |
| two seams side by side (5 and 6) | 294, then 300 ×5 | 290, then 300 ×5 |
| no seam | 300/300 ×6 | 300/300 ×6 |

- **The result reproduces with independent arithmetic, geometry code and sums.** The one imperfect case (side by side, half-turn seed 1: 97–98%) is the same volume and the same level as in the thread's `kit.py` (97%).
- Every sum here had exactly one self-consistent carry.

### What the two arithmetics are (all 65,536 pairs of 8-bit numbers, `review_check.py`)
- Plain ring: equal to a + b modulo 2ⁿ − 1 for all 65,280 pairs that have one consistent carry (the other 256 are the pairs where every position passes the carry on).
- Ring with one turn-over: equal to (a + 1) + (b + 1) modulo 2ⁿ + 1, with the result written as "result + 1", for all 65,280 such pairs. So the log's "arithmetic of 2ⁿ + 1" is right, with numbers stored one less than their value. In adder design this is known: the end-around carry for 2ⁿ − 1 and the inverted end-around carry for 2ⁿ + 1 on "diminished-one" numbers.
- In one line: going once round the plain loop is multiplying by 2ⁿ = +1; going once round the seamed loop is multiplying by 2ⁿ = −1. A join that hands things back turned over is what a Möbius twist is. The owner's "Möbius" was not a mistake.

### What had to be so, and what was found
- **Had to be so (symmetry):**
  - A plain loop cannot do the inverted carry: every slice has the same surroundings, so turning the two numbers round the loop must turn the answer round the same way, and the inverted carry does not behave like that. The 1–7% of 04:53 is forced.
  - "The seam moved": a loop with its seam somewhere else is the same loop with its slices renamed, so it must turn the carry over there. The 6 of 6 at 09:26 (and my join 3) is a check that the code is right, not a finding.
- **Found (not forced):**
  - That training on 8 bits gives a rule exact enough to run on 128.
  - That the seam-trained volume's rule is local enough for seams to be added, taken out and multiplied. Links reach two slices, and training showed the volume every local situation that seams far apart produce (an ordinary join, a join with a seam). Given an exact local rule, arrangements of well-separated seams follow. The table says the rule is that exact.
  - The real extrapolations are the local situations never seen in training: seams side by side, a seam at every second join. They work in 5 of 6 volumes fully and at 87–98% in the rest (mine and `kit.py`).
- So the careful statement is: **one trained volume plus a choice of where the seams go is a family of predictable computations**, because what was learned is one local rule and one local exception. That is the owner's "operations", demonstrated cleanly.

### Long carries (`ribbon/review_long.py`)
Random sums almost never contain a long carry, and published length-generalising adders are known to fail on exactly such structured inputs. Sums built with one carry that travels L positions (starting at a random place, so it often crosses the closing join and the seam); 100 sums per cell, 3 seeds each; exact after the usual 3 settling steps per slice / after 6:

| volume | 32 bits, carry of 0, 4 or 8, 16 | 32 bits, carry of 30 | 64 bits, carry up to 32 | 64 bits, carry of 62 |
|---|---|---|---|---|
| plain loop | 100/100 ×3 each | not run | 100/100 (seed 1) | 99/100, and 100/100 with 6 steps per slice (seed 1) |
| half-turn seam | 100/100 ×3 each | not run | not finished | not finished |
| mirror seam | 100/100 ×3 each | 100/100 ×3 | not run | not run |

- No wrong rule anywhere. The one miss (a carry across 62 of 64 slices) is settling time: right when given twice as long. Worth knowing: 3 steps per slice is only just enough for a carry that goes almost all the way round.
- Not finished when written: 64 bits for the seamed volumes and seeds 2, 3.

### Where this sits (two lookups, not a literature search)
- Networks with one shared local rule that learn addition on short numbers and run it on much longer ones are known (the "Neural GPU", 2015: trained to 20 bits, tested to 2,000), and so is their weakness on structured inputs (2016). The adders themselves are textbook.
- What I have not seen, and what is this project's own: the *geometry* of a trained volume used as the selector, and seams as parts that can be placed, moved and removed after training with the function following a design rule. I cannot say it is new to the field; I can say it is real, it is explained, and it is exactly the kind of operation the owner has been looking for.

### Limits and next checks
- One task family (a one-bit carry), one number per point, 3 seeds per seam kind, training at 8 bits only.
- The two seam kinds are not interchangeable (LOG 09:49: a swapped seam is read by 4 of 6 volumes). Useful: it shows the kit test can fail.
- "Any mark or only a twist" is still open (the owner set it aside at 08:47).
- Suggested: (1) a task whose message is more than one bit (a base-3 or base-4 carry), to see whether a seam can still turn it over or does something richer; (2) a seam trained to do something other than "not" (the kind of join decides what happens to what crosses it); (3) the kit on the plain-loop volumes that never saw a seam (04:29 says no, 3 of 6 ignore it: worth one line in the field notes, since it shows the seam's meaning is learned, not given); (4) 128 bits with a carry all the way round, at 3 and 6 steps per slice.

Files written to the laptop: `ribbon/review_check.py`, `ribbon/review_long.py`, and in `ribbon/results/`: `review_seam_check.json`, `review_long_plain_32.json`, `review_long_seam_half_32.json`, `review_long_seam_mirror_32.json`, `review_long32.log`, `review_long64_partial.log`. Please commit and push.

## 2026-12-07 11:25 (real clock): modes of the trained loops and bent rings at five lengths: why the bent ring does not grow

Owner (10:41–11:04): looking for a new front; "maybe we should focus on fixing this volume scaling issue"; "would eigen decomposition on stable clusters help us find a way in this?"; on the fixes I listed: (1) measure distance along the shape "is fundamental indeed, it is how I intuitively thought about it"; (2) grow by adding pieces of fixed curvature "sounds good, if the gains pay off the growth cost"; "let's test the decomposition first, then we decide on training". Also, on method (10:53): stay with visual intuition and shapes that share the problem's intrinsic pattern; a search over arrangements comes later, to dissect what does the job.

**What was done** (`ribbon/review_spectra.py`, no training). The 12 one-number-per-point volumes trained on wrap-round addition (looping cylinder and bent ring, with and without the axis term, 3 seeds) at 8, 16, 32, 64 and 128 slices. The update was linearised around its settled state. With the same bit pair in every slice (00, 01 or 11) the settled state is the same in every slice and the volume's modes are waves round the loop; for each wave (how far it turns per slice) the 16 × 16 block gives 16 mode strengths. Strength near 1 = a slow mode (activity that persists); above 1 = the state is unstable to that wave. The curve of strengths against wave is the volume's fingerprint. Also the full linearisation at the state reached on 3 random sums per length (up to 64).

**Results** (slowest mode, over all waves and the three inputs; exact = the thread's test score):

| volume | 8 slices (trained) | 16 | 128 | exact at 16 / 128 |
|---|---|---|---|---|
| looping cylinder, all 6 | identical curve at every length (to rounding) | same | same | .98–1.00 / .76–1.00 |
| bent ring, A0 s1 | 0.98 at a 3-slice wave | 0.56 | 0.77 | .97 / .58 |
| bent ring, A0 s2 | 0.82 | 1.00 | 0.93 | .05 / 0 |
| bent ring, A0 s3 | 0.99 at a 4-slice wave | 0.85 | 0.87 | .44 / 0 |
| bent ring, A1 s1 | 0.88 | **1.24 (unstable)** | **1.18** | 1.00 / 0 |
| bent ring, A1 s2 | 1.02 | 0.94 | **1.07** | .86 / 0 |
| bent ring, A1 s3 | 0.87 | **1.05** | 0.94 | .31 / 0 |

- **The loop's fingerprint does not change with length**, as it must when every neighbourhood stays the same (a check of the code as much as a finding). Its slowest mode is mostly the uniform one and always below 1.
- **The bent ring's fingerprint changes as soon as it grows, and does not come back.** On average the 16 strengths move 0.009–0.084 per wave and the slowest mode up to 0.31, most of it between 8 and 16 slices; beyond 32 the ring is nearly straight and the curve settles on the straight ring's curve, which is not the one it was trained on. Two of the trained 8-slice rings had learned a slow mode at a particular wavelength (3–4 slices) that exists only at that curvature and is gone at 16. In 3 of 6, larger rings have modes above 1: the resting state is unstable and the ring makes patterns of its own. That fits the other clone's note that the torus "answers confidently and wrongly" when lengthened.
- **What it does not do:** it does not predict which ring survives at 16 slices. A1 s1 has an unstable mode at 16 and is still exact there; A0 s2 moves little and fails. The uniform-input state is not the state during a real sum, and this is a linear view of a non-linear rule. The real-sum spectra (slow modes per slice) showed no clear pattern.
- **Reading.** The bent ring's rule is tuned to modes that only exist at its trained curvature; growing it moves them. A shape scales when its fingerprint does not change with size. That is a test any candidate geometry can be given cheaply.

**Consequences for the fixes (my recommendation to the owner)**
- Fix 1 (distance measured along the shape) keeps every neighbourhood and so the fingerprint identical by construction, like the loop; it will pass this test, and the open question is only whether it keeps anything the curvature was good for.
- Fix 2 (grow by adding pieces of fixed curvature, a coil wound round the ring) can be screened before training: measure how much each point's neighbour distances change between sizes (zero = fingerprint unchanged). Only shapes that pass need training.
- A training term "keep the fingerprint the same at two sizes" is possible but not proposed yet.

Files written to the laptop: `ribbon/review_spectra.py`, `ribbon/results/review_spectra_{cyl_loop,torus}_A{0,1}.json`, `ribbon/results/review_spectra.log`. Please commit and push. 12 volumes, 3 seeds per arm; one task.

## 2026-12-07 11:55 (real clock): shape screen: coils fail; "distance along the shape" is the loop we already have. Only topology and intrinsic curvature survive growth

Owner (11:36): "yes" to screening coil shapes before training, then training.

**Screen** (`ribbon/review_shape_screen.py`, results `ribbon/results/review_shape_screen.json`; no training). A 16-point motif in a cross-section of radius 1, placed along a closed centre line of length T (one slice per unit), carried by the curve's own frame; every partner within reach (1.6) of the points of one slice. Change of distance between length T and length 128 (mean over partners; largest), and partners that are more than 2 slices away along the shape but within reach through space:

| shape | T = 8 | T = 16 | T = 32 | T = 64 |
|---|---|---|---|---|
| straight loop (distance round the loop) | 0 | 0 | 0 | 0 |
| bent ring (the trained torus) | 0.24, largest 0.99; 201 far partners | 0.09; 2 | 0.04; 0 | 0.01; 0 |
| coils (centre line wound round the ring; radius 0.5–2, ⅛–½ turn per slice; 9 shapes) | 0.24–0.64 | 0.13–0.61 | 0.07–0.55 | 0.03–0.40 |

- **Every coil is as bad as the bent ring or worse.** Neighbouring turns of the coil come within reach of each other (up to thousands of far partners), and the ring the coil winds round still bends less as it grows. My fix 2 fails its own screen; nothing was trained on it.
- **Why, in one line:** a closed shape only 8 slices long, with a cross-section of radius 1 and a reach of 1.6, cannot be bent in ordinary space without some points seeing across the bend, and that seeing changes as it grows. Constant bending at every size needs room that a short closed volume does not have.
- **And fix 1 is already done.** Measuring distance along a bent ring, through a flat cross-section, gives exactly the looping cylinder: the loop *is* the bent ring with distance measured along the shape. It extrapolates 8 → 128 (other clone, 6 of 6 with the axis term). So the owner's principle was tested before it was named.

**Reading (for the owner's shapes programme).** In these volumes, what survives growth is topology and marks at single places (the loop, the seam: a gradual twist was invisible on long loops, LOG 04:29), not bending in space. Curvature can only scale if it is intrinsic, built into the distances themselves rather than into how the volume sits in space: a hyperbolic volume (the saddle in its ruffled, saddle-everywhere form) or a spherical one has the same neighbourhood at every point and every size, and so passes the screen by construction.

**Proposed next, waiting for the owner's choice** (nothing started): (a) train the bent ring at several sizes at once (8, 12, 16) to see whether a rule can be made indifferent to bending (cheap, 3 seeds, about 1.5 hours); (b) a first volume with intrinsic negative curvature (points on a hyperbolic tiling, distance measured in the hyperbolic plane), on a task with a branching structure, against a flat volume.

Files written to the laptop: `ribbon/review_shape_screen.py`, `ribbon/results/review_shape_screen.json`. Please commit and push.

## 2026-12-07 12:45 (real clock): a tree-shaped volume in curved space runs an OR tree 8 → 128 leaves exactly; the same tree in flat space crowds and fails. Parity was not learned by either

Owner (11:42): "ob", read as option (b) of the 11:55 entry: a first volume with built-in (intrinsic) negative curvature, on a task with a branching structure, against a flat volume. Built and run in the cloud by the reviewer; about 25 minutes of training in all. Code and results in `ribbon/tree/` (`geom.py`, `treevol.py`, `screen.py`, `draw.py`, `PREDICTIONS.md`, `results/`, `logs/`, `runs/`).

**The volume.** A binary tree. Every node carries the same motif of 8 points (positions in the node's own frame learned, as in `wave2.py`: no wires; what point j sends to point i is a sum of 4 distance bands times learned weights, cut at 1.6). Every child's frame is its parent's frame turned by ±0.7 rad and moved forward by 1. In the hyperbolic plane (Poincaré disk; distance = hyperbolic distance) that makes every node's surroundings an exact copy of every other's at every depth. In the flat plane the same construction runs out of room: 2^depth nodes on a perimeter that grows only linearly.
- **Screen first (no training, `screen.py`):** node pairs that are not parent, child, sibling or grandparent but come within reach. Hyperbolic, angle 0.7: 0 at every depth 3–7. Hyperbolic, angle 1.2: 0, 0, 3, 25, 97. Flat, angle 0.7: 8, 41, 170, 629, 2,191 (crowded already at the trained depth).
- Leaves get the bits (±1) as input; every node answers about the leaves below it; read out at every node. Trained at depth 3 (8 leaves, 15 nodes), 4,000 steps; tested at depths 3–7 (8 to 128 leaves, up to 255 nodes), 200 trees per depth, after 6 settling steps per level.

**OR tree** (every node: is any leaf below me on?). Share of trees with every node right, at depths 3 / 4 / 5 / 6 / 7:

| volume | seed 1 | seed 2 | seed 3 |
|---|---|---|---|
| curved, angle 0.7 | 1.00 ×5 | 1.00 ×5 | 1.00 ×5 |
| flat, angle 0.7 | 1.00 .29 0 0 0 | 1.00 .18 0 0 0 | 1.00 .14 0 0 0 |

- Nodes right (flat): 1.00, 0.93–0.96, 0.87–0.91, 0.79–0.85, 0.74–0.80. The flat root is still right (nearly always 1 at these sizes, so it says little); the errors are where branches overlap: nodes say "on" because a crowded neighbouring branch is on (picture `ribbon/tree/results/tree_or_depth5.png`: 0 of 63 nodes wrong in the curved volume, 7 of 63 in the flat one, all where branches meet).
- **The matched shape extrapolates 16-fold exactly (3 of 3); the mismatched one learns the trained size exactly and fails as soon as it grows (3 of 3).** It is the loop result again, for a branching problem: when the volume's shape matches the problem's, every neighbourhood stays the same as it grows. Here the matching shape needs curvature, and curvature built into the distances works where curvature in space did not (11:55).

**Parity tree** (every node: XOR of the leaves below): **not learned by either**, so it says nothing about scaling. At the trained depth the root was right 52–67% (curved, angle 0.7), 54–58% (curved, 1.2), 49–74% (flat); chance 50%. Nodes one and two levels above the leaves are learned (94–100%); the failure is at depth. 16 points per node and 8,000 steps (1 run): same picture (root 59%, the two lowest levels 99–100%). **H1–H3 of `PREDICTIONS.md` cannot be judged; the risk written there before running came true.** Likely cause: one number per point and a symmetric distance rule; XOR of XORs through settling is harder than a carry. Not investigated further.

**Majority tree** (one run each; not a fair task, noted after running: the majority below a node is not decided by its children's majorities, so no local rule can be exact): all nodes right at depths 3–7: curved 1.00, .64, .11, .03, 0 (nodes 0.95–1.00); flat .80, .02, 0, 0, 0 (nodes 0.98 → 0.45). The curved volume degrades far more gently.

**Rests on:** OR, 3 seeds per geometry, one angle, one motif size; the hyperbolic-angle-1.2 arm was run only on parity. The OR rule is the simplest tree task there is (a node is on if a child is); a flood of activity can do it, which is why the flat root is fine. Not yet run: OR with the curved angle 1.2 (crowding from depth 5: does it fail exactly there?), AND/OR alternating levels, parity with more numbers per point.

Files written to the laptop: `ribbon/tree/` (6 files), `ribbon/tree/results/` (18 result files, picture), `ribbon/tree/logs/`, `ribbon/tree/runs/` (18 trained volumes, 420 KB in all). Please commit and push.

## 2026-12-07 15:20 — AND/OR on tree volumes (curved vs flat): results

Files: `ribbon/tree/` (treevol.py with TASK=andor and DTRAIN, longer.py, PREDICTIONS.md, results/*andor*.json, runs/*andor*.pt, logs/).

Task: every internal node gets a random AND or OR gate as input; every node must show the right value. Train on depth 3 (8 leaves), test on depths 3–7 (up to 128 leaves). 3 seeds per setup. "Flood" baseline (answer "something below is on"): 0.82 of nodes right at depth 7.

Every node right, depths 3/4/5/6/7 (nodes right at depth 7 in brackets):
- Curved α0.7: s1 1.00 .93 .60 .32 .04 (.976); s2 1.00 .99 .94 .83 .64 (.995); s3 1.00 .97 .89 .72 .34 (.993).
- Flat α0.7: s1 1.00 .23 0 0 0 (.654); s2 1.00 .33 0 0 0 (.620); s3 1.00 .13 0 0 0 (.717).
- Curved α1.2: s1 .99 .92 .45 .02 .00 (.897); s2 1.00 1.00 .96 .58 .01 (.974); s3 1.00 .96 .78 .17 .00 (.948).

Predictions (written before): A1 (curved ≥0.9 every-node-right at depth 7) FAILED. A2 (flat learns depth 3, below 0.5 by depth 5) HELD 3/3. A3 (α1.2 matches 0.7 at depth 4, worse at 6–7) HELD: degradation follows where crowding appears.

Where the curved errors sit: at the top levels (root ~0.73–0.91), leaves and low levels ~1.00. A small per-level error compounds up the tree. Settling 4x longer (42→168 steps, no retraining) does not change it (longer_settling.json).

Follow-up, train at depth 4 instead of 3 (curved α0.7, 3 seeds; prediction written first: ≥0.7 at depth 7 in ≥2 of 3): every node right at depth 7 = 0.03 / 0.94 / 0.73 (was 0.04 / 0.64 / 0.34). HELD 2 of 3. Seed 1 stays stuck, so its problem is not training depth.

Plainly: the curved tree volume computes AND/OR, it does not just flood; flat space cannot past depth 3. It is not yet exact at 128 leaves in every run.

## 2026-12-07 19:35 — Sphere volume: the shape focuses, the trained rule does not keep it

Files: `ribbon/tree/` spherevol.py, sphere_screen.py, sphere_longer.py, PREDICTIONS.md (S1–S3 written first), results/sphere_*.json, runs/sphere_*.pt, logs/s_*.txt.

Why a sphere, which task: a sphere's own pattern is focusing. A wave started anywhere spreads and closes in again on the opposite point (antipode). Task: light a spot; only the opposite spot must end up on. Every point runs the same rule and sees only distances along the surface (reach 1.6, spacing 0.5). Control: flat disc of the same area, target = the spot mirrored through the centre.

Screen, no training (hand-built wave, 40 sources per shape): with a smooth input spot (width ~1) the opposite point is the brightest place in 40/40 at every radius 2, 3, 4, 6, 8 (232–3,715 points), and focusing grows with size (target peak / median 2.4 → 8.2). Flat disc: 20–42% (edge reflections focus a little). A one-point kick fails everywhere: its short ripples are slowed by the grid and stay at the source. Owner found that catch good (18:27).

Trained volume (6 numbers per point, learned gate as add.py; train radii 2 and 2.5; first 600 steps train only the "flash", then flash + held answer at two settle counts; 3 seeds):
- Held answer right at radius 2: 0.98 / 1.00 / 1.00. Flat disc: ≤ 0.12, except one seed at one count (0.27).
- Bigger spheres: radius 3 fails in all 3 at the trained step count; seed 2 recovers to 0.93–1.00 with 2–4× the steps. Radius 4 and 6 fail in all 3 (seed 1 at radius 4 points at the right spot, 0.97, but other spots are on too).
- The held answer also fades at radius 2 with 4× the steps in 2 of 3 (0.50, 0.65).

Plainly: the sphere does the work for a plain wave, and that gets better with size. The trained rule learned its own sphere (timing and loudness at radius 2–2.5), not the wave, so it does not grow. Setbacks on the way: training on a one-point kick stalled at chance in 5 tries (loss 0.693); fixed by the smooth spot, which the screen explained.

Next candidates: start the volume from the hand-built wave and train only the read-out and latch; or train on more radii (2–4).

## 2026-12-07 19:25 — Owner: size no longer matters; aim for small exact parts joined by the port

**Owner (19:23):** "I honestly don't mind large sizes now. Our training was so small." Asked for this to go in the review.

**Why it is fair.** Training was 8 inputs, testing up to 128 (16×). Up to about 2× the results are good:
- OR tree: 1.00 at every size, 3 of 3.
- AND/OR tree at 16 inputs: every node right in .93–.99 of trees.
- Sphere: .98–1.00 at its trained radius.

**What this changes.** Big systems come from wiring many small exact parts together through the standard port (laptop 14:52, 15:08), not from stretching one part. The goal moves from "graceful at 16×" to:
1. **Exact at the trained size, in every seed.** Today only some seeds are exact even at their own size (e.g. twist tree at 8 inputs: .97 / .80 / .885).
2. **More operations per shape, at a fixed size.** First candidate: the sphere's meeting point of two directions (light two spots; where their waves meet at the same time is the circle halfway between them), or several spots at once.
3. **Parts from different shapes joined through the port**, e.g. a sphere direction part feeding a tree logic part: the first board of matched shapes.

**Proposed next (not started):** sphere meeting point at a fixed radius, 3 seeds, predictions first.

## 2026-12-07 20:55 — Sphere meeting point: the circle is found in every seed, but drawn twice too thick

Owner (19:34): "Try the sphere suggestion now". Files: `ribbon/tree/` spherevol.py (TASK=meet), meet_detail.py, PREDICTIONS.md (M1–M3 written first), results/sphere_*_meet*.json, runs/sphere_*_meet.pt, logs/m_*.txt.

Task: two smooth spots lit together (at least 2 apart); only the points equally far from both must end up on (|d_a − d_b| < 0.35: a circle on the sphere, a line on the disc). Same volume and recipe as the opposite-point task; train radii 2 and 2.5; 3 seeds per shape. Fixed size, per the owner's 19:23 direction.

Radius 2, held answer at S steps (60 examples each):

| | recall (share of circle on) | precision (share of on points on the circle) | precision, 2× tolerance | ok, 2× tolerance |
|---|---|---|---|---|
| sphere s1 / s2 / s3 | .99 / .95 / .99 | .61 / .50 / .53 | .98 / .67 / .93 | 1.00 / .08 / .98 |
| flat s1 / s2 / s3 | .90 / .80 / .34 | .44 / .26 / .16 | .80 / .49 / .31 | .52 / 0 / 0 |

- M1 (sphere ok ≥ .8 with strict precision) FAILED: 0 in 3 of 3. The sphere lights the whole circle in every seed but draws it about twice as thick as asked.
- With 2× tolerance (chosen after seeing results; the opposite-point task's "clean" also used 2×): sphere near exact in 2 of 3, flat in none. M2 (flat worse by ≥ .2) holds on that score in 2 of 3; flat precision is lower in 3 of 3.
- Radius 2.5 (also trained), 2× tolerance: 1.00 → .90, .08 → 0, .98 → .33.

Plainly: one sphere, same recipe, does a second operation: "halfway between two directions". It finds the right circle every time; the line is blurred, and one seed in three is sloppy. The flat disc finds its line less well and lights more wrong points.

Possible fixes, not started: a thinner target with a stronger penalty off the circle; or the hand-built wave as the starting volume.
