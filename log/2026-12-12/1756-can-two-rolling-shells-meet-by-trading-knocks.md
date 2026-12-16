## 2026-12-12 17:56 — Can two rolling shells meet by trading knocks

Base aa0f5ca2. Two simulated bodies, one local rule. Can they meet without receiving positions, headings or range from one another? The first ball gives a quick pair, then repeats the pair after a probe interval while it stays still. The listener measures whether rolling made the signal stronger and takes over calling. Compare separate listening turns to trading immediately after moving, where both move between a given listener’s samples. Prefer the first if more meetings occur within the same move count. Check silence, constant loudness, one-way cuts, swapped bodies and an uneven floor. Record elapsed time too. No hardware commands.

Use the existing twin twice, different names only. The floor alone knows both poses. Equal emitted strength, radial attenuation and delayed synthetic pulses are assumptions. Calls, turn timing, step size, own-pose servo and loudness threshold are scaffolding. Near means both centres within 20 cm, successful rendezvous requires stopped exchange. Strong reception can be misleading on the uneven floor. Pilot eight placements then fresh draws.

Seeds 11 through 18. The first detector dropped quiet frames inside the long pair. Keeping those real silent samples restored the stop command. Hold met 8/8 on smooth and trade 7/8. Uneven seed 14 hold declared close at 33 cm. Keep the failed declaration. Flat ran out of steps and silence produced no moves. Freeze now and test seeds 91 + 7919 i, i from 0 to 23, same starts for both timing rules. Count moving probes, wall time and modeled drive joules to termination. Mute each direction and swap physical bodies including who starts. 48 moves or 300 s maximum.

## Two shells, one floor

Run node sphero/check-duet.mjs and python sphero/check-duet-browser.py (Chrome with Playwright). [Play the duet](../../docs/bolt/duet.html). Two live simulated bodies, independent state, same 20 ms plant and local rule. Each has a copy of the existing tap detector with an ideal quiet baseline and .04 threshold. The floor delays synthetic knocks at 4 m/s. Only the observer and propagation model use separation. Each pilot uses its own exact pose to servo a bounded step, an assumed inverse attenuation law for step size and an arbitrary 120 degree turn when strength fails to rise. Knock timing and turn taking are programmed. The calls are simulated emissions, with no self-noise, emission energy, or physical validation. Both names use the same dynamics. No Bluetooth.

| Protocol | Floor | Within 20 cm and stopped / 24 | False declarations | Median moves | Median seconds | Median drive J | Median supply J |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Hold | Smooth | 24 | 0 | 14.5 | 72.18 | 9.89 | 63.55 |
| Trade | Smooth | 24 | 0 | 16.5 | 55.82 | 12.38 | 54.80 |
| Hold | Uneven | 8 | 7 | 39.5 | 198.93 | 36.55 | 187.00 |
| Trade | Uneven | 5 | 12 | 34.5 | 117.07 | 29.64 | 118.97 |

Both timing rules met equally often on smooth floor. The cost ordering reversed with idle power. Medians include failures and observation limits. Flat strength yielded no meetings in either arm. Silent transmission yielded no moves. Cutting the first caller prevented movement. Cutting replies allowed only the first invitation. Exchanging the two physical sides and initial caller preserved outcomes. The two timing rules differ in delay and number of knocks as well as comparison timing. This does not isolate a cause for the difference on uneven surfaces.

The first useful hardware comparison is stationary reception of a common external tap on each ball separately. Then test whether a small movement by one has a repeatable, distinguishable signature in the resting other. Check the return path independently. Do not assume either ball can produce this toy's coded double knock.
