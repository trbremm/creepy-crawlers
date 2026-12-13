## 2026-12-13 07:07 — BOLT accepted timestamps and neutral goals under identical signals

Parent reproduced prior 24 to 0 to 24 and returns 19 to 0 to 16 at gaps 48 and 49. Preserving prior recovered 32/38 stock successes. Late and biphasic each admitted 72 with 51 negative. Five-tick coasting stayed positive in all 72, mean magnitude 107.83 versus saved 39.29 mm. Challenge was that prior was always one.

Fixed-input brain replay. Three seeds by five gaps (39,45,49,50,54) by five first-peak histories. The first is accepted normally, vetoed, absent entirely, missing its second tail packet only, or missing both tail packets. These histories are supplied admissions at the pulse socket. Independent masking of actual first-peak traces from the action runs confirmed 48/48 passes with both or only first tail packet and 0/48 with only second or neither. Both events now share the same 40 ms release delay. A parallel frozen Memory reads the original event times of admitted peaks. We replace just the Brain prior assignment on pulse for the alternative arms, preserving the rest. The second peak is admitted in all cases. Outputs of the saved-prior arm and unmodified delayed Brain match on every tick.

| Prior source | Wrong prior out of 75 | Motor sign differences five ticks after release |
|---|---:|---:|
| Always one at second test slot |57|57|
| Raw peak at most 49 ticks ago |18|18|
| Raw peak 40 through 49 ticks ago |18|18|
| Last accepted peak at most 49 ticks ago |0|0|

Only 18 true priors. Raw recency counted rejected first peaks in nine veto and nine masked cases. The narrower window lost all six accepted gap-39 cases and still admitted twelve rejected cases. Thus rawAt already supplied the answer in the original restricted test where a first peak always passed. Equal delays on both peaks also preserve elapsed time. There is no demonstrated advantage of the learned prior over an accepted timestamp on these isolated pairs. No claim about overlapping histories or other uses of the same memory.

Live action challenge. 24 new hungry starts times gaps 45 and 49 in the pinned rolling arena. Every local candidate waits two ticks, keeping the original memory. Either aligned rebound below -.10 admits. A repeat 40-49 ticks after the last accepted onset with a first-sample rebound flags the action as potentially ambiguous. No scoring labels are fed back. The ordinary goal is formed five ticks after release, 140 ms after onset. Hold that first repeat wheel pair unchanged for 100 ms then allow ordinary updates. A full matching waveform is scored both as true and as interference on the same path. Opposite desired signs give exactly one success per pair, whichever endpoint sign is chosen.

| Goal | True returns /48 | Interference approaches /48 | Mean absolute endpoint mm | Maximum mm |
|---|---:|---:|---:|---:|
| Full |36|12|48.02|102.03|
| Half |10|38|28.96|59.18|
| Arrived anchor |0|48|50.88|61.90|
| Anchor with +30 mm x offset |0|48|50.88|61.90|
| Anchor with +10 mm/s x drift |0|48|50.22|67.89|
| Anchor with -10 mm/s x drift |0|48|50.44|68.61|

Half lost 26 true returns and gained none against full. Anchor lost all 36 with none gained. Interference outcomes reverse those changes exactly. In 48 delayed true controls one first-sample flag changed wheels, contrary to hoped preservation, but all kept identical endpoint signs with 36 returns. All 48 single controls approached with unchanged wheel sequences. Gaps repeat underlying starts, including identical single histories scored at two deadlines.

The anchor goal uses a relative vector from latest arrived position toward the last arrived sample at first onset, whole-mm synthetic observations on a 100 ms phase-zero clock with 20 ms delivery. Constant offset cancels exactly. Only that vector is packet-based. Ordinary goal placement, steering and yaw alignment still use ideal pose, onset and rebound use simulated 20 ms packets and holds are actuator substitutions without internal effort correction. Host-only operation is unproven.

Verdict. Reject the anchor here. Half shortened displacement without improving paired strict success. Do not select a compromise without a reason to value one error more. Next compare a single common delay on all peaks against immediate first response plus an accepted timestamp on fresh short and boundary gaps. Check first-action losses under missing packets and whether the same prior can be recovered without delaying ordinary single approaches.

Reproduce with node volumes/bolt_pascal/prior_socket.cjs NEW_PRIOR.json and node volumes/bolt_pascal/neutral.cjs NEW_ACTION.json. Run node volumes/bolt_pascal/check_neutral.cjs on preserved results/prior_socket.json and results/neutral.json. Local simulation only.
