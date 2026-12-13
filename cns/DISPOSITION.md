# The last beat BOLT expected

Open [Knock twice, below the rolling replay](../docs/bolt/echo.html#omission). Leave brain 2 at two seconds. Select Last only, then Without last. The irregular train changes from +29 to +41. Quiet is +38. Try four seconds.

## What drove the choices

The original [pilot](BOLT.md) has no light choice. Its taught repetition boost cannot explain an effect in this assay. After the delay we take only the recurrent flee and rest fields and their last outputs into separate fresh copies of the same frozen brain. Nothing else crosses. A stale prior, motor plan, ear, adapted receptor or timing line cannot reach the probe. The two frozen meadow gates receive hunger 1 and fatigue 0 throughout. Replacing flee alone carries every measured command difference. Replacing it with quiet state removes them. Rest alone transfers none.

This is a fixed sensor replay with zero executed motion, identical pose, work and noise within pairs. The baseline pilot still computes counterfactual commands. The test checks its goals, pulses, queue and delay line have cleared. No physical device or moving light search. The [original rolling results](BOLT.md) were separately rerun and say nothing about transfer.

- Six simulated acceleration bursts start at ticks 60 through 210, regularly every 30 ticks or with the inner four displaced. The original leveled onset detector finds every one. The [stacked stationary ear](../sphero/results/tapear/exam-stack.json) lost weak events at high noise. This replay uses the pilot detector in a clearly detectable range, without the extra template. A 30-tick copy is a fixed forecast at one tempo. It cannot infer that a train ended.
- The experimental adapter adds the pulse and a reflected delayed pulse. Coincidences cancel. Exchanging pins flips the sign, two reflections restore addition. Absolute error drives the existing 12-tick occupancy reader, then the flee evidence input. Quiet, regular and irregular yield 0, 2 and 12 discrepancies. Straight addition, raw pulses and disconnected inputs are controls. The slow arm samples the stretched signal every tenth tick, then probes at normal speed. Clock division changes both sampling and decay. There is no learned forecast or persistent error counter.
- Each test starts on a fresh pulse. Frozen light recognition (starts 31–33) compares a 12-sample copy and the same strip raised 120 lux with a 60-sample survey. A designed adapter maps rejection to .35 and recognition to .10. The other fork uses .90 or sweeps evidence from 0 to 1 by .01. Neutral uses 0. All use the same gate readout and first eligible signed command at +5 ticks. This tests a shared decision socket, not two independent learned skills. The light mapping supplies the distinction by design. No history enters it.

## Test against the prediction

[Pre-log and decisions](../log/2026-12-13/0119-does-a-bolt-knock-leave-shared-state.md). All three existing 1× lane pairings, no fits. Development 401–403 (9 starts, repeated for the sweep), fresh 811–822 (36) and omission 921–932 (36). Each start includes three histories and repeated conditions. Noise and light vary but many pulse sequences collapse to identical inputs. These are three brains, not 36 independent models.

No original or normal-rate mirrored request or reversal threshold changed after two seconds. The largest original field difference from quiet was below 7e−10. Even with the slow clock 0/36 met the predicted joint effect. All novel strips were rejected, 33/36 copied strips located correctly. All misses were lane 3 and retained.

| Brain 2 after 2 s | New | Copy | Strong | First reversal |
|---|---:|---:|---:|---:|
| Quiet | 38 | 97 | −97 | .46 |
| Regular, slow | 29 | 90 | −97 | .44 |
| Irregular, slow | 30–31 | 91–93 | −97 | .44 |
| Irregular, slow without forecast | 41 | 97 | −97 | .47 |

The strong probe is near saturation. Even the graded threshold never separated regular from irregular in the slow arm. Neutral stayed +97 in lane 2. By four seconds all slow commands and thresholds matched quiet, despite small field differences. Lane 1 gave no slow change at two seconds and lane 3 shifted threshold .60 to .59 for both trains.

In the fresh omission test the last discrepancy alone reproduced new-light commands within two units and reversal thresholds within .02 in 36/36. Removing it left +41 after irregular knocks in all 12 lane 2 cases. The earlier errors still matter slightly. The final missing beat supplies the apparent caution in this fixture. This rules out selective accumulation here. A predictor with evidence about when a sequence will stop would let us distinguish a surprising omission from an ordinary ending.

## Reproduce from the root

Use Node 22.17+ and Python. Commands print JSON for comparison with the archived files. The original development file precedes the extra controls and sweep.

    node cns/disposition.cjs
    node cns/disposition.cjs --fresh
    node cns/disposition.cjs --tail
    python -B cns/check_disposition.py
    node cns/verify-echo.cjs --moving --full
    python -B cns/check_echo_browser.py

[First pass](disposition-dev.json) · [Sweep](disposition-sweep-dev.json) · [Fresh](disposition-fresh.json) · [Omission](disposition-tail.json). Histories run quiet, regular, irregular. Scores run novel, copy, strong, neutral. Onsets are hundredths. Delta is the largest absolute field difference from quiet. Swaps carry irregular flee with quiet rest, then the reverse. Python checks the saved rows and page data. Use --export on the Python audit to rebuild the page sample. Browser verification needs Chrome and Playwright.
