## 2026-12-17 11:52 — Does Chorus echo an omitted beat? (#608)

Prediction from 1f8a0c9d before running. L233 suggests reusing the
irregular replay and fitting the reader first. I expect more than half
the original mean lag-16 gain to survive replacing the single draw
with three period-16 draws. Match draws, windows, signs by event order,
fast input and noise. Spacing still changes pulse count and energy.

Intervenability. For "parrots" test timing in the lag-16 output with
the pulse port silent. Pair regular and jittered trains ending with
the same pulse. Expect different internal states but no sustained
excess absolute output on missing beats. Compare each expected read
time with its two neighbours four ticks away, subtract the jittered
contrast, and check the last real pulse as a positive control.
Look for positive mean excess and at least five of six positive
assignments on BOTH first and second omissions for each reader.
A timed echo would motivate a phase-shift test. No sign is knowable
for an absent random pulse. This is exploratory replay.

### Most of the gain survives matching the draws

| Training | All ticks 16 | All ticks 32 | Sign 16 | Sign 32 | Fast |
|---|---:|---:|---:|---:|---:|
| One draw at 16 | .13146 | .00301 | 92.03% | 56.98% | 11.998 |
| Three at 16 | .13345 | .00243 | 92.27% | 57.56% | 11.966 |
| Three at 16, 8, 32 | .18879 | .00260 | 96.00% | 57.36% | 12.038 |

Adding draws at period 16 gained .00199 (3/6). Changing spacing at
matched draws gained .05535 (6/6, range .03941–.09680), or 96.5% of
the original .05733 difference in means. This is a sequential comparison,
not an independent causal percentage. Splitting one draw changes the
windows and initializations. Varying spacing also changes the number
of training events and energy per tick. Lag 32 remains weak.

### Writing a difference and hearing a beat

After identical final pulses the RMS difference across observed sites
was .1706, then .1202, .1199 and .1159 at 16, 32 and 48 ticks.
Earlier timing still affected activity. A difference alone cannot
identify a rhythm code or distinguish it from trajectory divergence.

| Reader | Last real beat | First missing | Second missing | Regular minus jitter, first | Second |
|---|---:|---:|---:|---:|---:|
| One draw | .85265 | −.02204 | .01042 | +.00544 (5/6) | −.00363 (2/6) |
| Three at 16 | .84241 | −.02056 | .02058 | +.00579 (5/6) | +.00031 (3/6) |
| Pooled | 1.09753 | −.02958 | .01390 | +.01147 (5/6) | +.00448 (3/6) |

First three columns are regular-train contrasts in absolute output
units. The first omission was a shallower dip than after jitter.
No reader cleared the two-omission rule. These sign readers can
recall a supplied pulse without reliably continuing its cadence.
The test leaves open whether a separate timing reader could recover
phase. Try shifting the earlier beats with the final pulse fixed
and test for a corresponding shift in activity during silence.

### Rerun

    python -m pandora.chorus_echo
    python -m unittest pandora.test_chorus_echo pandora.test_chorus_irregular pandora.test_chorus_rhythm pandora.test_chorus_return

NumPy 2.5.4, OPENBLAS_NUM_THREADS=1. [Runner](../../pandora/chorus_echo.py)
and [rows](../../chorus-arrow/echo.json). Same [#608 replay](1140-chorus-irregular.md)
on seeds 121–123, both physical assignments, draws 1/4/5 with
2390/2389/2389 scored training ticks and draw 9 test. Original and
pooled scores checked against saved rows to 1e-10. This reuses the
test set. The six assignments share three boards.

Draw 10 runs 128 consecutive 256-tick bursts per assignment and
condition without resets. Pulse magnitude 4, ticks 0 through 176
every 16, jitter independently uniform −6 to +6 on interior events
only. Matched fast stream, noise and pulse signs throughout. The
pulse port falls silent for 79 ticks. Read the lag-16 sign estimate
at 192, 208 and 224. Subtract mean absolute output at ±4 from absolute
output at center. Average bursts then assignments. JSON echo arrays
give regular then jittered contrasts in time order. External analysis
alone knows event times. Fixed-input replay, no feedback or new
creature capability. Eleven tests passed. Independent review pending.
