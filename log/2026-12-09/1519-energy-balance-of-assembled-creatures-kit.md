## 2026-12-09 15:19 — Energy balance of assembled creatures: kit, design and predictions


Owner (12-09, via the coordinator): "what do you think of energy balancing on assembled volumes? What kind of analysis can we run there? And
how that affects information flow and computing" -> yes to: build the analysis, run it on the fruit fly, the seeing bug and the biped, then
try a "sleep balance" of the join gains without retraining.

**Code.** `library/energy.py` (the kit, nothing trained), `energy/rigs.py` (the three creatures stepped one brain tick at a time, with named
ports, volume views, nudges), `energy/analyze.py` (one JSON row per creature instance and world). Every volume here runs
h' = (1-a) h + a tanh(A h + W h + drive), so one kit reads all of them from recorded states:
- **budget**: per volume mean |h|, energy (mean h^2), share saturated (|tanh| > .95) and silent (|h| < .02); per port arrow length.
- **spectrum**: Jacobian of each volume's own update at visited states; spectral radius rho, settling time tau = -1/ln rho ticks.
  For field-port cells also the local DC gain input arrow -> output arrow (an exact adder: 1).
- **information**: Gaussian MI (bits, best lag) from the true target bearing to each port down the chain; Gaussian transfer entropy
  between neighbouring ports; per adder the join SNR (delivered arrow vs the exact sum a + b one tick late).
- **twin runs**: copy creature + world, nudge one port by 0.05 for one tick, run both, follow |difference| at every port and in the
  body's motion: gain and latency per join through the closed loop, and the half-life of the body's difference (how fast it forgets).

Creatures as the toys run them: fly `NORM=1 NORM_PART=norm_e05_avg_s{seed}` (normalizer eye, shelf adders sum_avg_s*); biped
`SWITCH=clock CLOCK=delay`, gains `gains_walk_s3_r2`, PIN 2, walking at 0.4 m/s; seeing bug = `vision/seebug.py` Seer (shelf bearing
mirror pair + steer) on bug 2222, 4 and 8 segments, eyes of 8/12/24.

**First look** (smoke tests, 1 world each, 3 s fly / 3 s biped / 20 s bug, so only a hint): the fly's adders run cold: `steady` and `turn`
carry median arrows of .005 while the adder's own error is ~.04; their join error is 16-23% of the signal (lean, climb 6-9%), and 50-77%
of their points are silent. The eye volumes settle slowly (rho .90, tau ~10 ticks), adders fast (rho .57, tau 1.8), the biped's relay
clocks have rho 1.17 (a travelling front regenerates: locally unstable by design). In the bug the eye carries 3.1 bits about the food
bearing and the steer only 0.4: the steer part saturates (37% of points) and passes little more than the side.

**Plan.** (1) Analysis on 3 seeds x densities ½x-3x x 2 worlds (fly, biped), bug 3 seeds x 2 body sizes x 3 eye sizes x 2 worlds.
(2) **Sleep balance** (fly, biped): each adder sits behind a per-component input scale S, out = part(S a, S b) / S, which is the same law
for an exact adder. Record the creature's join traffic on calibration worlds; at birth, each instance replays that traffic through its
OWN adders (its own cloud) at a grid of S per component and keeps the S with the smallest error against a + b. No teacher beyond the
adder's own definition, no training. (3) Test on fresh worlds (fly 700-709, biped W0 950) against the toy's wiring.

**Predictions.**
1. Fly: balance raises the scale of `steady` and `turn` (and `level`) by 3-10x; their join error drops below 10%; fruit +1 to +3 per 20 s
   at 1x-3x (3 seeds), no new crashes. ½x stays broken (not a gain problem, calibration log).
2. Biped: balance finds a placement scale near the hand-picked PIN 2 (1-4) and raises the knee adder's; walking up-rate unchanged at
   1x-3x (already 95-98%), speed tracking a little better; ½x stays broken.
3. Information: MI from bearing to `steady` rises after balance (the cold join is where bits are lost).
4. Bug: nothing to balance law-preservingly (steer is not linear); analysis only. The eye -> steer join loses most bits at every size.

## Results (added later the same session)

Runs: `CREATURE=fly|biped SEEDS=1,2,3 MS=0.5,1,2,3 WORLDS=500,501 (fly) / 900,901 (biped) ETAG=_shelf python energy/analyze.py`
(24 creature-worlds each; fly 20 s, biped 10 s walking at 0.4 m/s; 6 nudges x every source port per world, followed 200 ticks).
Raw: `energy/results/{fly,biped}_shelf.json`; tables `energy/results/summary_{fly,biped}_shelf.md` (`python energy/summary.py`).

**Fruit fly** (means over 3 seeds x 2 worlds; ½x / 1x / 2x / 3x):
- Fruit 13.8 / 25.3 / 24.3 / 24.7. Adders: **no point saturated** at 1x-3x, but `steady` and `turn` are 73-80% silent and carry median
  arrows of .002-.004 (lean .11, climb .14-.16). The normalizer cells are the hot spot by design: 45-53% of their points saturated.
- Spectral radius: adders .54-.58 at 1x-3x (settle in 1.6-1.9 ticks), eye rings .87-.89 (8-9 ticks: the eye is the fly's slowest,
  "memory" element), normalizer .58-.67. At **½x everything runs hotter**: adders .62-.77 (steady 38 ticks), eyeH up to 144 ticks in one
  run, normalizer .80 and its DC gain 2.3 (1.07-1.21 at 1x-3x).
- DC gain of the adders: 1.00-1.03 at 1x, .92-.98 at 2x-3x (under-gained by ~5%, as the calibration thread found).
- Information about the fruit's bearing (bits, best lag), 1x: eye arrow 3.2, lean 1.4, level .27, steady .17, turn 1.4; upright eye 2.4,
  climb 2.2. Most of the drop along lean -> level -> steady is by design (each sum mixes in tilt and haltere rates), not loss.
- Join error (|delivered - exact sum| / |sum|), 1x: lean .17, level .13, steady .16, climb .08, turn .33; ½x .34-.76.
  The replay below shows this error is proportional to the signal (smoothing over the 1.8-tick settling), not a floor: the "cold join"
  idea of the first look was wrong.
- Twin runs: a one-tick eye nudge passes x.37 (= GE) to lean, then x1.0 down lean -> level -> steady, two ticks per join; turn x.34
  in one tick. The body's difference halves in 32-43 ticks (eye), 62-68 (attitude chain), 5-6 (yaw); after 200 ticks 15-22% of it remains
  at 1x-3x, **29-34% at ½x** (the loop forgets half as well).

**Biped** (½x / 1x / 2x / 3x): speed at 0.4 asked .07 / .33 / .20 / .37 (seed 3 at 2x walks backward, known). Adders: no saturation;
knee adder 56-62% silent; radius .54-.57 (½x .65-.74); DC gain 1.01-1.04 at 1x, .90-.97 at 2x-3x. Relay clocks: radius .78-.92 at
visited states (the smoke test's 1.17 was at the front's leading edge; a relay front regenerates), settle 4-34 ticks. Pitch information
reaching the placement arrow 5.5 bits (1x), 3.6 at ½x. Join error 1x: place .05, swing .13, knee .14, stance .04 (½x .20-.35).
Twins: the walker forgets a nudge in 2-4 ticks (half-life) and keeps 1-4% after 200 ticks (5-7% at ½x).

**Sleep balance** (input scale S per adder component from replayed traffic, own cloud; calibration worlds 400-402 / 930-932, fresh test
worlds fly 700-709, biped 950-951 x 7 tests; raw `energy/results/balance_fly.json`, `balance_biped.json`, `balance_biped_v2.json`):
- **Fly: no change.** Fruit per 20 s shelf / slept, 1x: 22.8/22.8, 27.8/27.9, 25.8/25.8; 2x: 23.6/23.7, 25.4/25.6, 25.4/25.5; 3x:
  23.7/23.7, 24.7/24.9, 24.1/24.3 (seeds 1/2/3, 10 worlds each). ½x: 18.0/16.0, 13.8/12.6, 12.1/11.9 fruit with crashes 8/12, 7/1, 21/7.
  The replayed join error fell only 3-15% at 1x-3x (20-40% at ½x): an adder's error scales with its signal, so moving the traffic up or
  down barely helps. Prediction 1 wrong (scales stayed 0.5-1.5, not 3-10x; no fruit gained).
- **Biped: worse.** Round 1 had a bug in my grid (it could not go below 0.5 while the walker's own scale is 0.25; walked backward,
  logged, not used). Round 2 (grid x0.25-8 of the walker's own scales) lowered every scale (placement 2 -> 0.5-1, swing and stance
  0.25 -> 0.06): the replay prefers small arrows (the adder compresses near its school limit .5). On fresh worlds (42 runs per cell)
  up-rate ½x/1x/2x/3x .74/.95/.93/.98 against shelf .74/.93/1.00/.98, but it **creeps at 0.21-0.26 m/s when told to stand** (shelf
  .03-.10) and misses the mark by .58-.78 m at 1x-2x (shelf .11-.35): a small constant error grows when the arrows shrink, and the gait
  cares about that offset more than about the join's RMS error. Also: the walker with **no PIN** (every adder at 0.25, "flat") is as
  good as the shelf's PIN 2 here (up .67/1.00/1.00/.98, mark .06-.54). Prediction 2 wrong. Neither balance adopted.

**Heat sweep** (`python energy/heat.py`: every link of the fly's five adders x k, 3 seeds x worlds 500-502, 1x; `results/heat_fly.json`):

| k | .6 | .8 | .9 | 1.0 (shelf) | 1.1 | 1.2 | 1.4 |
|---|---|---|---|---|---|---|---|
| fruit | 22.0 | 24.4 | 25.4 | 25.8 | 26.1 | 26.6 | 26.2 |
| crashes (9 runs) | 0 | 0 | 0 | 3 | 4 | 6 | 8 |
| adder radius | .42 | .49 | .52 | .56 | .60 | .64 | .70 |
| DC gain | .68 | .86 | .94 | 1.01 | 1.08 | 1.14 | 1.23 |
| join error | .33 | .17 | .12 | .15 | .17 | .22 | .28 |

Hotter adders amplify (DC gain > 1) and the fly flies faster and eats more, until it starts to crash; colder ones lose signal. Per seed the
join error is smallest at k = 1.1 (seed 1), 0.9 (seeds 2, 3), and **seed 2's crashes appear exactly where its adders run hotter than
their precision optimum** (0 crashes at .6-.9, 3-7 at 1.0-1.4); seed 1 keeps gaining fruit to 1.2, seed 3 to 1.4.

**Next (running): heat sleep.** Per creature instance, each adder replays the recorded traffic at link scales .8-1.2 and keeps the k with
the smallest error against a + b (its own definition; no task teacher). Prediction from the map: seed 2 cools (k .8-.95) and stops
crashing at 1x (+0 to +1 fruit), seeds 1 and 3 change by less than 1 fruit; at 2x-3x (DC gain .92-.97) it warms the adders by 5-10%
and gains 0-1 fruit; ½x is not fixed. Fresh worlds 700-709, the same as the shelf arm above.

**Heat sleep results** (`CREATURE=fly SEEDS=1,2,3 MS=0.5,1,2,3 ARMS=heat ETAG=_heat python energy/balance.py eval`; per instance each
adder replays 2,000 ticks x 3 calibration worlds of its traffic at link scales .8-1.2 and keeps the k with the smallest error against
a + b; raw `energy/results/balance_fly_heat.json`; the shelf arm is `balance_fly.json`, the same worlds 700-709 and clouds):

| density | seed 1 shelf / heat | seed 2 | seed 3 | paired difference (30 worlds) | crashes shelf -> heat | median k per adder |
|---|---|---|---|---|---|---|
| ½x | 18.0 / 17.9 | 13.8 / 14.2 | 12.1 / 12.6 | +0.27 ± 0.32 | 36 -> 16 | .80-.90 (cools) |
| 1x | 22.8 / 23.0 | 27.8 / 27.2 | 25.8 / 25.4 | **-0.27 ± 0.10** | 2 -> 1 | .80-1.05 |
| 2x | 23.6 / 24.4 | 25.4 / 26.5 | 25.4 / 25.4 | **+0.63 ± 0.15** | 0 -> 0 | .95-1.10 (warms) |
| 3x | 23.7 / 24.2 | 24.7 / 25.5 | 24.1 / 24.4 | **+0.53 ± 0.14** | 0 -> 2 | .90-1.10 (warms) |

Prediction (2x-3x warm by 5-10% and gain 0-1 fruit): right. Seed 2 at 1x (cools, stops crashing, +0-1 fruit): half right (2 -> 1 crash,
-0.6 fruit). ½x not fixed but crashes fall by more than half. The k a copy picks varies from world to world (.8-1.2: each world draws a
new cloud), so the choice is noisy. **Verdict: small and mixed (~).** A real effect at 2x-3x (the adders' 5% under-gain is restored
from their own replayed traffic, no teacher) and at ½x for crashes, a small loss at 1x. Not adopted into the toys: the fly toy runs field
adders at 1x since the integration pass, where this would not help.

**Seeing bug** (`CREATURE=bug SEEDS=1,2,3 BODIES=4,8 EYES=8,12,24 WORLDS=100000,100001 ETAG=_shelf`, 36 runs, 60 s;
`results/bug_shelf.json`, `summary_bug_shelf.md`): food 11.0-13.2 a minute with 4 segments, 7.0-8.8 with 8. The eye arrow carries
.77-1.24 bits about the nearest food's bearing, the steer line .22-.62: **the eye -> steer join loses most of it** (prediction 4 right).
The steer is hot: a one-tick eye nudge of .05 moves it x3.6-5.7; 9-17% of its points saturate (it was schooled to turn hard to the side).
The cord passes the steer's bits head to tail with no loss (.40 -> .41), no saturation, slow (rho .84-.92, 10-15 ticks). Eye arrow median
length .11-.26 with 24 ommatidia, .40-.70 with 12, .28-.37 with 8 (the 8-segment bug with the 24-eye eats least, 7.0).
Clock, wave and legs saturate 48-58% (rhythm is bang-bang).

**Site:** new page `docs/energy/` (live view: each creature's volumes as stippled balls, settling rings, saturation hatching, threads by
bits; a recorded twin run replayed as a burnt glow, `CURVES=1` runs `results/*_curves.json`), landing button, journal line.
Traffic recordings (`results/traffic_*.npz`, 17 MB) are not committed: `python energy/balance.py record` rebuilds them.

**Next ideas:** a standard arrow length in front of the bug's steer (the fly's normalizer cell); judge balances by the body's own
sensitivity (which error components the twin runs say matter, e.g. the placement offset) instead of the join's RMS; heat sleep on the
field adders; temperature as a tool for the chooser's slow settling (decision thread).
