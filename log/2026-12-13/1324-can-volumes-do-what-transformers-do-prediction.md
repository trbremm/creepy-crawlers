## 2026-12-13 13:24 — Can volumes do what transformers do: prediction

The owner meant **transformers**, not tensors (12:22: "I brain farted the wrong word, but the findings are still useful"). The tensor answer stays ([log 12:20](1220-can-volumes-do-what-tensors-do-prediction.md), `tensorvol/`). This entry extends it.

**Lookup.** `python lookup.py attention` found only BOLT's "attention reflex" (a listening controller, not content routing) and the hive's small language models (SmolLM2-135M; `made_of: language model`), whose pool lead says reversing two demonstrations flips a frozen reader's answer: in-context behaviour already lives on the shelf, as a transformer. Lessons that bear: L98 (products need a second ripple or a twist), L72 (choosing needs a ring-wide mean; jitter decides near-ties), L08 (one tick of lag per join), L44 (below 1x a part acts like its sample).

**Formal map (theory, before running).** A transformer layer is a shared per-token rule (like a volume's point rule) plus attention: each token takes a **weighted mean** of all tokens' values, weights exp(q·k) normalised. So:
- Attention is already an averaging rule. Copying every token m times leaves its output unchanged exactly (the weights renormalise). A volume's link is the same mean with weights from **distance** (a fixed kernel); attention's weights come from **content**, over everything.
- A volume is a transformer with a distance mask: attention whose score is a fixed function of separation, cut off at a reach (relative-position bias). Nothing new is needed in that direction.
- A transformer as a volume needs three things the tensor study measured: a summary that reaches every point (L72's ring-wide mean), a product q·k at each point (L98: a twist, which is how rotary position codes work, or a second-ripple read-out), and a normaliser (a ratio of two means, or inhibition).
- Position: a transformer has no geometry and gets position from codes; rotary codes turn the query and key arrows by an angle proportional to position, which is the twist join. A volume's position is its place: what is near is linked, and a travelling signal turns time into place.

**The open question I will test.** In-context recall (an induction head: when the current token appeared before, answer the token that followed it). Volume version, built from operations the shelf already has: the context is a **travelling wave** down a strip of ring slices (one slice per tick of lag; each slice passes its arrow to the next through a density-averaged local link and is read by the field port), the match is the arrow dot product per slice (a twist), and the answer is a ring-wide content-weighted mean along the strip (attention, as a mean). The transformer control does the same with exact token arrows. Tokens are arrows at A evenly spaced angles, so neighbouring tokens differ by 2π/A.

Predictions (`tensorvol/induction.py`; 500 trials per cell; 3 strip draws per density; alphabets 4, 8, 16; lags 2-31):
- Even rings at any density ½x-3x: as good as the transformer (transport is exact quadrature of a first ripple).
- Jittered rings: each hop turns the arrow a little, fixed per draw. Recall holds while the summed turn stays under half the token spacing, so the reachable lag shrinks like (spacing / turn per hop)²: fine alphabets (16 tokens) lose long lags first; ½x loses more than 3x.
- Duplicating every token in the transformer control changes nothing (exact); dropping half the strip's points changes the volume only through the sample.
- Change my mind: even rings lose recall at ½x (transport not exact), or jitter damage does not grow with lag (no accumulation), or the alphabet size does not matter.

Local-only routing (no strip-wide mean) is not run: by L08 an answer from lag s reaches a reader at one end after about s ticks, so recall within T ticks covers lags up to about T. That is inferred.

Roles as before: one session is manager, treasurer and project specialist. No new blind adviser for this extension (treasurer: the transformer half rests on the same harmonic and mean arguments the adviser already reviewed).

## Result (13:50)

Runs: `python tensorvol/induction.py` (link width 0.3 rad) and `WIDTH=0.6 TAG=_wide python tensorvol/induction.py` (added after the first pass, as a control for the ½x failure). 500 sequences per alphabet, 3 strip draws per (placement, density), alphabets 4/8/16, lags 2-31, beta 60. Under a second of CPU each. Table and discussion: [tensorvol/README.md#transformers](../../tensorvol/README.md#transformers). Toy [docs/volume/transformers.html](../../docs/volume/transformers.html), JavaScript replay of three exported Python strips: 60 of 60 answers agree.

Against the predictions:
- Transformer control 1.00 for 4/8/16 tokens, and 1.00 with every token copied 3 times. **As predicted** (attention is a normalised mean).
- Even rings 1x-3x: 1.00 for all alphabets. ½x with the 0.3 rad link: **prediction failed**, 16 tokens 0.12 [0.08, 0.53], 8 tokens 1.00 [0.73, 1.00]; arrows turned up to 44° over the strip. The cause was named before the control: 8 points 0.79 rad apart under a 0.3 rad kernel. Control with a 0.6 rad kernel: 1.00 at ½x for every alphabet. Same law as PR 293 / L44 (a pattern finer than the sample), now for the links of a memory.
- Shaken points (0.08 rad): ½x 16 tokens 0.38 (narrow), 0.77 (wide); 1x-3x ≥ 0.97. Partly as predicted (½x worse than 3x), but damage did **not** grow clearly with lag: per-hop turns are fixed by the draw and partly cancel.
- Scattered points: fine alphabets fail at every density (16 tokens: 0.08-0.46 narrow, 0.07-0.19 wide). The wide link made scattered points **worse** (bias from averaging over clumps), an unpredicted result.
- Fine alphabets fail first: as predicted.

Lookup and reuse: L98 (the match is a product: given here as a twist), L72 (the strip-wide mean is the ring-wide mean), L44 and PR 293 (finer than the sample), L08 (local-only reading costs a tick per hop; inferred, not run). New lesson L102.

Next: replace the hand match with a schooled second-ripple part (L98) and the exp-weighted mean with the L72 chooser; then put the strip in a creature that must remember which cue came before food (a living use of in-context recall). Pool lead submitted.
