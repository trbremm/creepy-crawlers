# Does harmonic interference come back as imagination?

[Prediction](../log/2026-12-16/0000-t1-echo.md) ? [Mendel](../mendel/stem_echo.py) ? [Live twin](../pandora/stem_echo.py) ? [Results](results.json) ? [Matched fork probes](branches.json)

Three noisy ten-second T1 simulations, 19 pulses each, acceleration only, inferred velocity. No hardware movement. A broad Horizon seam with 1,024 contacts receives the harmonic stem's interaction. At each feedback site let a and b be the two incident amplitudes and f the existing scaled tanh. Each face contributes its share of f(a+b) proportional to incident amplitude minus its solo response. Use unit slope at zero. The contributions sum to f(a+b) minus f(a) minus f(b). Either wave alone produced zero interaction. Swapping the two inputs exactly swapped the projected loads.

Six sensed accelerations and the delivered motor copy address the seam. The current cue reads the old resting deformation before the two trees unfold. One tenth of half the recalled face difference enters the two imagined roots with opposite signs. The next stem pulse writes its interaction back. This input separation, key, readout and gain are designed. The sign distinguishes the past and future inputs. It does not label imagination versus physical experience. This added plastic tissue supplies storage. The earlier fading state has not been shown to consolidate by itself.

## Delayed transplant

Each of 48 recorded interactions was written to fresh tissue once or three times, followed by the same three later experiences. Only resting deformation transferred to fresh tissue for the original cue. Target is the signed feedback vector from the original loads. Pooled vector RMSE is in millionths of m/s?. Correct orientation requires a dot product above 1e-14.

| Writes | Error | Correct orientation |
|---|---:|---:|
| One | 2.017 | 43/48 |
| Three aligned | 1.227 | 43/48 |
| Three alternating | 2.609 | 43/48 |
| Three reversed, later experiences unchanged | 10.085 | 4/48 |

Three aligned writes reduced individual errors in 37/48 cases. With all writes reversed, displacement stayed identical and signed bending negated exactly. Reversing readout restored the original. For naturally occurring writes across a whole life, the final rest-only transplant recovered 41/48 orientations versus 27/48 with a mismatched cue.

Replaying the original branching state with delayed transplants gave 35/48 closer terminal patterns after three aligned writes versus one. Pooled terminal vector error fell 36% against the same branch generator given perfect recall. This checks transmission of the stored content, not future accuracy. Repetition was imposed in replay.

## Closed loop

The first pulse had empty memory. On 54 subsequent pulses, cutting the return on identical state changed both sides' terminal predictions in 46 cases and at least one side in 47. Four-tick fixed-history probes changed motor requests in 42 cases. Threshold 1e-10 in vector norm. Median peak motor change was 3.90e-7 mm/s. Maximum position separation from the earlier stem across all lives was 3.16e-7 mm. No useful movement difference or preference established.

Midpoint reloads and fresh offline replay matched. The fork probe checks all 1,500 requests and 57 original trees before comparing the transplanted responses. Trials share histories.

    python -m pandora verify frankenbolt-echo
    node --permission --allow-fs-read=frankenbolt-echo --allow-fs-read=pandora/echo_probe.mjs --allow-fs-read=volumes pandora/echo_probe.mjs frankenbolt-echo
