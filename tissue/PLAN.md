# Plan: tissue classification by counting cells

Written 2026-12-01 by the audit session (Claude in VS Code) at the owner's request. It turns the direction in
REVIEW.md (2026-12-01 09:45) into ordered steps. Where it adds something to REVIEW.md, the line is marked **(added)**
with the reason. Nothing here has been run yet.

## The claim being tested

A tool trained once on a general sub-skill (finding and counting nuclei), kept whole and frozen, plus a tiny read-out
trained on a handful of labels, can tell tissue types apart. The goal is to show the approach works, not to beat
end-to-end CNNs (about 95% on this test set). Research use only.

It counts as working if both hold:
1. **Counter:** total-count relative error of about 15% or less on PanNuke fold 3, and the density maps visibly sit on nuclei.
2. **Tissue:** counts (with or without colour) clearly beat colour-only and the random-init counter at the same label
   budget, with the gains on the cell-driven classes (LYM, TUM, NORM, STR, DEB).

"Clearly" is fixed now, before any result **(added: so the bar cannot move afterwards)**: at 50 labels per class, the paired
difference in macro-F1 is positive in at least 13 of the 15 runs (5 label draws × 3 counter seeds), against each of the two controls.

## Rules carried over from the Life audit

These are the mistakes that produced wrong conclusions last time.
- **Every claim needs its control at equal budget:** same number of features, same training steps, same label draws.
- **Paired comparisons:** all conditions use the same label draws, and differences are reported per draw, not as separate medians.
- **Independent seeds:** 3 counter seeds trained separately. Say how many independent runs each number rests on.
- **Train to convergence**, or report the error at several step counts.
- **Never choose anything on the test set.** Window radii, Gaussian width and regularisation are fixed in advance or chosen on a held-out part of the training data. VAL-7K and PanNuke fold 3 are looked at once per condition.

## Stage 0: set-up (about 1–2 hours, mostly downloads)

1. Packages missing from `.venv` today: `scikit-image`, `scikit-learn`, `scipy`, `huggingface_hub`, `datasets`, `pyarrow`. Add them to `requirements.txt`.
2. Data goes outside the repo, for example `C:\Users\trbre\data\`. Record the paths in LOG.md. The disk has 231 GB free.
   - PanNuke, 3 folds (a few GB; check the size before downloading).
   - Kather VAL-7K in full (800 MB).
   - Kather 100K: stream a fixed pool of 500 patches per class (4,500 patches) and save it. 200 per class × 5 draws come from this pool. Avoids the 11.7 GB download.
3. `tissue/` layout: `data.py` (loading, downsampling, density targets), `volume.py` (the model), `count.py` (stage 1), `features.py` and `tissue.py` (stage 2), `results/`, `runs/`.
4. **Smoke test before any long run:** the whole pipeline end to end on 50 PanNuke tiles and 20 Kather patches per class, a few steps each. Discard the numbers.

## Stage 1: the counting tool (about half a day)

**Model (`volume.py`).** The shared-rule volume from `ca/spatial.py`, changed in four ways:
- RGB input (three input weights per layer instead of one);
- any image size (the Life code fixes the board at 16×16);
- padding by reflection at the edges, not wrap-around;
- 6 output channels (5 nucleus types + total) instead of 1.

**Design decision to settle first (added).** With 3×3 links and 5 settles, a neuron sees only 5 pixels in each direction. At
0.5 µm/px a nucleus is roughly 10–20 pixels across, so 5 settles cannot see a whole nucleus. Start with 12 settles and
compare 5 / 12 / 20 on a validation split of fold 1+2. This is the most likely reason for stage 1 to fail.

**Data.** PanNuke downsampled by 2 to 128×128. Targets: a Gaussian (σ = 2 px) at each nucleus centroid, computed from the
instance masks at full resolution and then halved. Colour augmentation by HED jitter, plus flips and rotations.
Folds 1+2 train (hold out 10% for validation), fold 3 test.

**Training.** MSE on the density maps (targets scaled up so the loss is not tiny). 3 seeds. Time one step in the smoke test and
set the step count from the validation curve; expect 10–30 minutes per seed on the GTX 1650.

**Report, on fold 3, per seed:**
- mean absolute count error per tile and relative error, total and per nucleus type;
- the same for two baselines: haematoxylin blob counting (`rgb2hed`, threshold, local maxima), and always predicting the training-mean count **(added: without it, 15% has no scale)**;
- a figure of image | true density | predicted density for about 8 tiles, including bad ones;
- optional **(added)**: a plain small CNN with the same number of weights. This says whether the shared-rule volume matters or any small network does. Not needed for the main claim.

**Gate:** if the total-count relative error is above about 15%, or the maps do not sit on nuclei, stop and fix this before stage 2.

## Stage 1b: does the counter survive the move to Kather? (added, about 1 hour)

Kather patches have no nucleus labels, and the stain and scanner differ, so stage 2 could fail for a reason unrelated to the idea.
- Figure: 3 patches per class with their predicted density maps.
- Mean predicted count per class. LYM and TUM should be high; ADI, BACK and MUC low.
- Correlation between the counter's count and the haematoxylin blob count per patch.

If the maps look wrong, normalise PanNuke with Macenko to the Kather reference and retrain the counter, before spending time on stage 2.

## Stage 2: tissue from counts (about half a day)

1. Run the frozen counter (3 seeds) once over the 4,500-patch pool and VAL-7K. Cache the density maps.
2. Features from the maps, per type and total: counts in windows of radius 4, 8, 16, 32, 64 px, summarised over window positions by mean, standard deviation and 10/50/90% quantiles; plus the overall count.
3. Read-out: logistic regression on standardised features. Regularisation chosen by cross-validation inside the labelled training patches only.
4. Label budgets 10, 50, 200 per class; 5 draws each, the same draws for every condition; test on all of VAL-7K.
5. Report accuracy, macro-F1 and the confusion matrix, and **accuracy on the five cell-driven classes separately (added: ADI and BACK are nearly trivial by colour and inflate the overall number).**

**Conditions:**

| condition | what it tests |
|---|---|
| counts, multi-scale | the main result |
| colour only (colour histograms, mean HED) | how far colour alone gets |
| colour + counts | the realistic combination |
| random-init counter, same pipeline | whether training the tool matters |
| overall count only | whether scale matters |
| haematoxylin blob counter, same multi-scale pipeline **(added)** | whether a *learned* counter is needed, or any nucleus detector will do |
| total channel only, no nucleus types **(added)** | whether nucleus types carry the result |

Expect the random-init control to be strong **(added)**: random local filters with multi-scale statistics are good texture
descriptors. If it comes close to the trained counter, the honest reading is "multi-scale texture statistics work", not "counting works".
Report the number of features in every condition, since with 10 labels per class the feature count alone changes the result.

**Gate:** the pass rule at the top. If it fails, write down which classes and which control, and stop before stage 3.

## Stage 3: mixed spacing (only if stage 2 passes)

Replace the fixed windows with learned layers at mixed spacings (dilation 1/2/4 interleaved) on top of the frozen density maps.
Compare at equal weights, equal label budget and equal training steps against:
- the fixed multi-radius windows from stage 2;
- dilation-1 layers only;
- **(added)** dilation-1 layers with enough depth to see the same distance, so that "mixed spacing" is not confused with "sees further".

Also show each layer's 2-D spectrum for mixed against plain spacing, as REVIEW.md item 6 describes.

## Order and stopping points

| step | needs | rough time | stop if |
|---|---|---|---|
| 0. set-up, downloads, smoke test | internet | 1–2 h | a dataset is unavailable |
| 1. counter, 3 seeds | GPU | half a day | count error above about 15% after the settle-count comparison |
| 1b. counter on Kather | GPU | 1 h | maps do not sit on nuclei even after stain normalisation |
| 2. tissue read-out and controls | CPU mostly | half a day | pass rule fails |
| 3. mixed spacing | GPU | 1 day | – |

After each gate: a LOG.md entry with the numbers, then an audit pass by a separate session before the next stage.

## Open points for the owner

1. **Two Claude Code sessions are working in this folder.** One should own `tissue/` so they do not write the same files. Suggestion: the working session builds, and this audit session checks each stage at its gate.
2. **Life work:** let the running `toolfit.py` finish and log it, then pause the rest, as REVIEW.md says.
3. **Flocks** (`swarm/`) remain the other candidate for a "fuzzy" test, where the true behaviour is a blend of three parts. Not part of this plan.
