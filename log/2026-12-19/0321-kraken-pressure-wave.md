# Can a single returning wave redirect a reach?

Prediction before running. Start at the [two leaf-10 pressures](0301-kraken-pressure-feedback.md) in selected world 105. Reuse L231 and the [Historian swap witness](../2026-12-17/2157-swap-witness.md). Lookup returned no direct single-write test. Pandora's return-memory pupil concerns edits in a recorded school. Here challenge the pressure circuit with a paired wave exchange.

At lesson 43 on (10,15), feedback arrives eight ticks after injection. Allow two ticks for reflection and root gating and four more for descent. At tick 14 (cue tick zero), exchange the right leaf 15 descending wave for one tick, leaving both memories untouched directly. Predict decision 67 on (12,15) will follow the donor in both directions. Compare sham, same-time neighbor 14, and adjacent ticks using the donor at the matched time. Also move the same donor pulse one tick early or late, removing the original. Expect weaker writing late. Score the final probe vector separately. No additional cue or feedback enters after the intervention within that lesson.

Then load the unmodified or exchanged pressure states immediately before 67 into the original three archived swimmer postures using the v14 graft with only depth reduced from six to four (v15). Test the same pair once. Use the original settled panel at 124 ticks, radius 1.53, angle 1.14, clearance, existing eye gain, blinded control and 25-tick hold. Expect at least one matched contact reversal in A or C. B failed at onset previously. No posture selection or tuning.

Timing follow-up before running. In A, shifting the strong pulse to early, on time and late led to three different final vectors (91, 60 and 28 errors). The gate is tanh(12 times the decaying local trace). Compensate only pulse amplitude by the ratio of the on-time gate to the shifted gate. I predict both early and late will return to the exact on-time decision vectors in both directions. This is diagnostic scaling by the evaluator. Do not feed it into the animal. Because each down site has only one outgoing edge to the store, matching that single write should suffice if timing acts only via aperture.

## Results

[Matched reach film](../../kraken/results/wave-v1/pulse.mp4) · [Measured forks](../../kraken/results/wave-v1/wave.json) · [Physical replay](../../kraken/results/wave-v1)

At lesson 43 both histories had pressure -0.943698 stored at right 15, trace 0.140760 and positive feedback. The incident waves at tick 14 were -0.008512 and -0.997558. Swapping the one sample changed the next stored pressure from -0.951648 to -1.875452 or vice versa. It switched decision 67 in both directions. Exchanging the neighboring leaf's sample or either adjacent sample at the destination left both original held-out vectors intact. Those adjacent samples were zero. Moving a real pulse offers a stronger timing test.

| A receives the stronger return | Stored pressure | Choice 67 | Errors on 193 unseen pairs |
|---|---:|---:|---:|
| Original weak return | -0.951648 | + | 28 |
| One tick early | -1.902750 | − | 91 |
| On time | -1.875452 | − | 60 |
| One tick late | -1.837720 | + | 28 |

The early and late vectors exactly matched the original B and A vectors respectively. B receiving A's weak wave at any of the three times gave A's 28-error vector. In A, scaling the early and late waves to -0.969163 and -1.039655 restored exactly the on-time pressure and all 193 final decisions. The reverse compensation also matched exactly. This is the expected consequence of the designed decaying aperture. The downstream trajectory can be sensitive to timing even when matching the effective write removes the timing effect. The evaluator manipulated signed pressure, including one magnitude above one within the allowed range.

### Physical fork

The v15 genome selects depth four. All training is outside the simulated body. We copied the 287 pressure sites after lesson 66, delivered cue (12,15) once and changed no motor code. Positions and velocities matched before target presentation within each posture. The two terminal values at presentation were about +1.620 and -0.146.

Swimmer A changed first contact from positive at offset 18 to negative at 19 with the stronger return. The reciprocal intervention reversed that outcome. Both held for 25 ticks. Cutting the pressure outlet left only the negative contact at 21. B hit at onset and is invalid in every fork. C stayed positive, changing timing from 25 to 36. With the outlet cut C stayed positive at 26. The two reciprocal interventions share one motor situation per posture. This is one selected successful reach out of three postures. It does not show beneficial learning in the water.

Run from repository root with the archived grove data. The optional silent movie uses Pillow, imageio-ffmpeg and Windows Segoe UI. The last two commands create local intermediate frame files.

    python -m cajal.grove_wave --swim
    node kraken/routes.mjs kraken/results/wave-v1 waveFilm 0
    python cajal/grove_film.py kraken/results/wave-v1 --wave

The pressure panel replayed identically before adding the compensation rows. The movie checks pre-offer frames match and verifies both first contacts and holds against the scored trials.

Next distinguish an insufficiently strong negative eye signal in C from a posture that physically favors one side. Compare identical pressure histories with gain interventions and matched timing without changing the learner. Separately test whether fresh worlds show the same timing sensitivity.
