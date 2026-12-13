## 2026-12-13 19:34 — Can the cells choose their own temporary readers?

#81 genome-couriers. Owner asks what to splice, when and to whom under limited energy and local information. Push and merge current progress through #76 separately. Computational experiment only.

Pre-run plan. Two local writer cells on a sliding forager can pay to address either of two nearby motor cells for one frame. Each motor samples its own direction of motion and local scent trend through a copy of #72 ear 29. Use #76 valid ordered splices. A writer senses local concentration differences, its local motion sign and remaining packet supply. The simulator supplies transduction, the body, clock, reachable ports and a hard energy budget. Only meals select genomes. No access to food coordinates, optimal actions or correct packets. Rerun with fresh worlds, record bottlenecks before any tuning.

Blind adviser expects sparse sending at cue changes and asks for matched shuffled destinations. Project adviser predicts fixed per-writer routing may tie despite damage from swapping destinations. After exchange keep both tests and the first changed movement. L50 and previous selector tie motivate training-selected constant alternatives. Expect dynamic splice choice and timing to matter more than addressing. Reject a need for a choice if the simpler constant policy ties or beats it on held-out meals. Exact packet replay with one attribute permuted tests reliance, separate from closed-loop interventions. Three independent searches, one evaluation, keep failures, stop even on a shortcut. Treasurer funded 8–12 minutes for research plus integration separately.

Training freeze before opening the test worlds. Meals on 28 training worlds were 48, 44 and 47. As a check against sending mere movement labels, also pick the best of 64 static six-symbol to sign mappings on training worlds and replace the receiver computation. Shuffle only one field at a time within each writer across the 48-frame episode. Use all 192 new worlds per line. Fixed alternatives constrain the trained policy, so cannot prove superiority over separately evolved architectures.

### What survived the live loop

One grown ear (line 29), two writer cells and two motor ports. The inherited tables have 36 entries per cell. Each entry is silence or one of twelve addressed instructions. Two trinary scent differences come from opposing probes 0.55 body units from the writer, cut at ±0.035. Other inputs are the sign of local motion and a high or low reserve bit. The two receiver inputs are velocity sign and nondecreasing scent at its own site. Ties are positive. Each 12-tick reader lasts one beat. Two simultaneous replies add, then clip to a sign. Velocity retains 69% and gains 0.49 per stroke. A meal within 0.92 units places a new item relative to the swimmer. Only the reserves for messaging are limited. Every delivery costs one of twelve units per writer, regardless of length or destination, with no refills. Both addresses are equally accessible. No route finding or physical transport cost here.

Each seed kept eight elites among 52 slots for 90 generations, scoring only meals over 28 fixed training worlds per seed (81000 + seed). All results below use the same 192 unseen courses (810081) per seed for 48 beats. These are 576 episodes, not 576 independent evolutionary runs. All three lines retained.

| Policy or intervention | 11 | 29 | 47 | Meals |
|---|---:|---:|---:|---:|
| Live writers |204|214|233|651|
| Fixed splice per writer |147|88|104|339|
| Fixed destination per writer |110|76|133|319|
| Regular release |186|152|164|502|
| Fixed sign per symbol |93|153|75|321|
| Block delivery |0|0|0|0|
| Shuffle splices |35|37|36|108|
| Shuffle destinations |66|42|45|153|
| Shuffle send times |33|50|34|117|

Fixed alternatives use the training winner among 36 splice pairs, four destination pairs or 64 assignments of one motor sign per symbol. The last removes the receiver's dependence on its own input. Regular release uses the most recent request every fourth beat, holding it until changed. It can repeat an old request and change expenditure. Closed-loop cuts change future sensations and thus later choices. These are interventions on the frozen policy. No competing architecture was evolved.

The final three rows replay each sender's recorded decisions on a moving body with live receivers. Shuffle only one attribute per episode, preserving total expenditures, destination counts and code counts. Timing moves entire packets among empty and occupied slots. Exact unchanged replay recovered meal scores. Bypassing the memoized table and executing every delivered splice with the #76 interpreter recovered every recorded frame. In the first world of line 11, changing only the first address redirects velocity from (0.49,0) to (0,0.49) at identical energy. The other sender is silent. The intact policy outscored the destination shuffle in 410 episodes, tied in 156 and lost in 10.

Contrary to the prediction, fixed partners hurt more in aggregate than periodic release. Each of the six writers contacted both recipients in 142–188 of its 192 episodes and used several splices in 176–189. They spent 11,868 of 13,824 possible messages. Never sending means no initial movement by construction. The comparison with fixed choices is more informative. This demonstrates context-dependent use of a supplied vocabulary. It does not show the vocabulary, transport or anatomy emerged. The next comparison would train direct signed action messages from scratch.

### Replay

Run from the root with Node 22, Python, Playwright and local Chrome. Supply unused filenames for the Node outputs. Search and check files both reproduced byte for byte. The check reads the archived freeze.

    node volumes/genome_couriers.cjs fresh-couriers.json
    node volumes/check_couriers.cjs fresh-checks.json
    python volumes/build_courier_toy.py
    python volumes/check_courier_toy.py

[Play](../../docs/volume/couriers.html) · [Local rules](../../volumes/COURIERS.md) · [Training](../../volumes/genome_couriers.cjs) · [Freeze](../../volumes/results/genome_couriers.json) · [Controls](../../volumes/check_couriers.cjs) · [Every episode](../../volumes/results/courier_checks.json) · [Fifth beat](../../volumes/results/courier_view.png)

The first trail uses seed 11, world zero. On beat five the same instruction reverses the response. After reset a tap near the upper left changed the opening packets from [3,0] to [0,8] in offline Chrome at widths 1280 and 390. The unedited first trail ended with one meal.

Manager decision. Stop after the frozen comparison as the Treasurer recommended. Approximately ten minutes elapsed through research, repair, browser and initial integration checks, including overlapping fresh and project advisers and Treasurer. Merge checks run separately. No aggregate token meter. No shelf credit claimed. Prior costs of 2,614,784 cached input, 38,057 uncached input and 12,612 output remain outstanding with no cleared balances.
