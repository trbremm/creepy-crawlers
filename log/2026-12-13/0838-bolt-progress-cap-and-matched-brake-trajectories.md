## 2026-12-13 08:38 — BOLT progress cap and matched brake trajectories

Parent reproduced 30 to 10 stale false retreats with capture-window filtering and 10 true plus 10 false retreats from including late first reports. Slick matched zero gave 6/18 vs both brakes 13/18 and eight beyond 5 mm. All five failures were seed 3. No evidence that increasing magnitude alone rescued a crossing.

Brake challenge. Rechecked the 12 eligible paths on each floor in clean_force.json. Within each start the same body, inputs and commands run up to the brake. The recorded velocities agree exactly through command onset. Only held magnitude differs. All five intervals and steering restart times match. Mean source-axis velocity in mm/s follows. This is diagnostic only.

| Floor and command | Entry | +20 | +40 | +60 | +80 | Release +100 ms |
|---|---:|---:|---:|---:|---:|---:|
| Nominal 100 |119.38|112.86|103.66|92.50|79.94|66.41|
| Nominal 150 |119.38|111.31|99.39|84.64|67.87|49.71|
| Slick 100 |140.02|139.23|135.71|130.13|124.20|118.37|
| Slick 150 |140.02|138.85|134.25|128.32|122.50|116.76|

Slick deceleration is similar in the last three ticks under the two commands. This is consistent with limited traction. Entry states differ between floors and these trajectories do not identify the source of the limit by themselves.

Live comparison. Twenty-four new starts across three seeds and two floors. The cap attenuates only the common wheel drive of the first accepted approach to 70 percent while the last two arrived positions, rounded to mm, are at least 8 mm apart. A uniform arm applies 70 percent throughout that approach. Preserve differential turn exactly. The new port gets no floor, seed, future repeat or simulator motion. Position capture is every 100 ms with 20 ms delivery. Recompute the multiplier every 100 ms starting with the first goal. The pilot still steers at 20 ms outside its initial five-tick locks with ideal pose and heading. The local voter uses actual signed hits. Eligible brakes begin 60 ms from peak at magnitude 100 for five ticks. Repeat steering resumes at 160 ms. Actuator-side scaling leaves the pilot's internal wheel accounting unchanged. Every single/repeat pair had identical actual wheel histories before the possible second event.

| Floor and approach | Returns /12 | Beyond 5 mm | Brakes | Single distance at 1.6 s, mm | Reached 50 mm /12 | Mean ms among those reaching |
|---|---:|---:|---:|---:|---:|---:|
| Nominal base |12|12|8|101.39|8|757.5|
| Nominal uniform |12|12|8|86.08|8|887.5|
| Nominal cap |12|12|8|95.12|8|770.0|
| Slick base |8|5|8|102.53|12|1101.7|
| Slick uniform |12|12|8|92.30|8|930.0|
| Slick cap |10|10|7|98.49|12|1101.7|

On slick the cap gained two genuine returns without strict losses. Uniform gained four. The shorter conditional time for uniform hides four formerly successful 50 mm approaches now missing at the deadline. The cap preserved all twelve slick first-passage times. On nominal it delayed five of eight. Single distance was lower on average on both floors. Only one cap case lost brake eligibility, world 454906, which returned either way. All arms retained all single, short, expired and positive-tail signs. Matching biphasic interference reproduced every canonical wheel sequence, so the two and four new genuine returns are exactly two and four new false retreats on those paired labels. There is no prevalence claim.

Surprise. In 454920 the cap first altered a wheel at 137. At the repeat both paths were 54.0 mm ahead, rolling at 137.2 vs 136.9 mm/s. At brake onset speeds were 147.4 vs 146.6, yet at release 131.9 vs 118.4. Final projection changed from +8.3 to -7.3 mm. Approach speed alone is an inadequate explanation. In 454921 and 454922 cap endpoints were still +3.5 and +1.5 mm.

Verdict. Keep the cap as a practical comparison for the single-approach tradeoff. Next diagnose the larger post-brake divergence. Hold the same braking commands across matched entry bodies and compare actuator lag and residual shell rotation separately from translation and yaw in diagnostic replays. Test whether a short history of issued common drive plus observed travel predicts the difference. Hidden state must remain outside the controller.

Reproduce with node volumes/bolt_pascal/approach_cap.cjs NEW.json and node volumes/bolt_pascal/check_approach_cap.cjs against preserved results/approach_cap.json and results/clean_force.json. Existing runners and results untouched. Simulation only.
