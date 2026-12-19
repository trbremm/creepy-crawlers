# Who felt it first?

Prediction before running. The original December 6 LOG_tentacle.md hub lesions and library/GROWING.md suggest keeping a complete local loop and testing what survives growth. Pandora growth brief returned a recovery tool unrelated to neural transport. Lookup led to the skin and timing lessons. Reuse the validated rhythm colony, v16 skin, synchronous pressure step and Sea. This is a local experiment with the existing Mendel interpreter, no automated Pandora growth route for this anatomy. Preserve historical defaults.

Start one active arm on a passive eight-arm body. Add a second, then four, then eight. Retain experienced tissue and let new siblings start fresh. The fixed nerve ring and central visual sheet should carry a real touch to other arms on different clocks. I expect the closest neighbor to respond via the ring first, followed by a slower visual change. On identical sensory replay, cut each route and both, and erase only acquired central pressure to separate development from fixed wiring. Then compare a live fork where the body can carry information too. No scores select actions or determine growth. A transfer of signals alone cannot establish cooperation.

The initial run placed objects on the skin at birth. Two of three selected contacts had zero ascending residual. One changed neighbors after two ticks. Keep this condition as original. Move objects clear of the arms and predict that a fresh onset will carry more information than the next sample if contact persists. Compare erasing the central memory at that same instant in the live tank too.

Clear starts all produced a new positive pulse then zero. So would simple persistence. In the 500 adult frames of seeds 11, 29, 47, there were 2, 8 and 5 arm-samples respectively with no current or preceding touch and absolute upward signal above .05. Prediction before the fork. At the first such event replace only that one upward forecast with the previous touch. Expect neighboring motor divergence with identical input, equal to muting the message, absent with both paths cut. Expect some tip drift live. Repeat on seeds 61, 83 and 103 with the same threshold and preserve missing cases. The new seeds use the same family of geometries. Check especially for oscillatory prediction errors after release.

## One quiet sample crossed two paths

Watch [seed 11](../../kraken/results/ring-v1/octopus.mp4). At 6.28 s the last segment of the coral arm had contact. At 6.30 and 6.32 all eight touch receptors were quiet. At the second quiet sample the sum of local forecasts was still about +0.106. A signed residual of −0.10594 went up the cord. In the slow replay the white circle locates the tip, even when it crosses the mantle in this planar model. Numbered markers identify the two affected neighbors. Gold dots mark sensor contacts and larger amber disks show food. The central dots represent descending visual pressure. The display follows the body. The 10 s live run plays at half speed, then the replay pauses on two samples. The difference between forks is too small to identify from the swim alone.

In a copy of that state, substituting the preceding sensory sample for the forecast on that single edge for 20 ms left local touch, local learning and motor connections intact. The first differences in neighboring torque commands were 0.000272 and 0.000282 at +40 ms. On fixed input, keeping only the visual return delayed the first detectable neighbor difference to +80 ms. Keeping only the peripheral return gave +40 ms. Removing both gave exactly zero motor difference over 60 samples. Timing is mostly set by wiring. In live water more distant arms changed as early as +60 ms, also receiving whole-body signals. A latency map from moving trials alone would overstate neural reach.

| Seed | Sample | Arm (1-based) | Upward signal | Largest tip separation in next 1.2 s, m |
|---|---:|---:|---:|---:|
| 11 | 316 | 1 | −.106 | .02176 |
| 29 | 282 | 1 | −.080 | .00819 |
| 47 | 247 | 3 | −.144 | .00569 |
| 61 | 182 | 4 | −.122 | .00507 |
| 83 | 187 | 4 | −.165 | .01219 |
| 103 | 198 | 7 | −.082 | .00327 |

These are first qualifying events with an external threshold, not random samples. All six showed the same two timings at a 1e-10 torque threshold. The last three were additional seeds after choosing the probe. Their offsets repeat some geometries. Muting the ascending pulse and substituting persistence agreed. This equality is expected on two zero samples. Erasing only accumulated central memory also changed live movement, a different intervention. Near release the signal can alternate in sign. A short error after repeated loss and recovery can be predictor overshoot. No inference of imagination, deliberate help, learned routing or improved hunting.

## What was supplied

Pandora's existing body check returned eight arms of eight segments with no reported problems. The earlier funnel route does not grow this hierarchy. Local obstacle 43 records the missing supplier. Mendel validates the inherited rhythm colony plus three bounded coefficients. Each arm keeps a 32-cell recurrent lobe, local prediction tissue, material and rhythm adaptation and a segmented motor plane. The experiment disconnects old lateral history, gland diffusion, cross-arm forecast taps and neighboring motor-plane light reads. Body signals, including reward, remain shared. The 72 new pressure sites form eight sectors with local residual inlets, a diffusive ring, delayed visual coincidence memory and a competitive visual return. The central projection and residual formula are engineered. Forecast weights and central memory change through experience. No target coordinates, hand, teacher, jet, remote service or evaluation metric supplies actions. The inherited motor mapping was evolved earlier.

One, two, four and eight enabled arms are an imposed schedule. All eight physical arms exist from the start. Inactive outputs are disconnected, contact is masked and dormant lobes are replaced at activation. The central field persists, even in sectors without an active arm. The body and global reward reset between tanks. In the clear single-arm stage there was movement and predictor adaptation but no contact. This does not demonstrate a trained isolated grasp or anatomical growth. The next comparison would keep the same marginal touch history while changing whether one arm's prediction is useful to another.

## Replay

Run from the root with Node 22. For each of 11, 29, 47 run the recorder with original and fresh instead of ghost as well. Ghost uses all six seeds. Use separate output folders. The [compact records](../../kraken/results/ring-v1/runs.json) retain the original and clear starts as octo and octofresh, the six probes as ghost and a detailed difference trace for the filmed event. Source indices in JSON are zero-based. The first two batches predate the added persistence probe.

    node cajal/kraken_ring.mjs scratch11 11 ghost
    node cajal/kraken_ring.mjs scratch11 11 restart
    python kraken/ring_film.py scratch11 octopus.mp4
    node kraken/free-test.mjs
    node kraken/forecast-test.mjs kraken/results/forecast-v1/genome.json

Cold Node restarts reproduced 60 torque frames for every ghost event. The historical free test passed and the forecast result matched the original JSON. The film uses Pillow, NumPy, imageio-ffmpeg and Windows Segoe UI. Decoded 706 frames at 25 fps, 720 × 1120. This is a simulated lead.
