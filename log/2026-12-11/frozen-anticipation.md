## Frozen composition for anticipation

Prediction before running. Can a number-to-angle part, twist join, and independently schooled vector adder compose into a constant-velocity projection with every weight frozen? Inputs are a position arrow, a velocity arrow, and a positive horizon code. The exact reference is position plus horizon times velocity. Three existing angle parts and three existing field adders will be crossed on 32 held inputs followed by abrupt reversals. Replacement controls make either the twist or the adder exact. The stale observation is the no-projection control.

At 1× density, predict that all nine compositions improve over stale observations after settling. Check the first four ticks and later ticks separately. A loss after reversal could reflect different port settling times, even when the arithmetic holds on steady inputs. The result is a probe of composition. The robot controller stays outside this experiment.

Ran 288 deterministic replays, crossing three frozen number-to-angle seeds with three frozen field-adder seeds on 32 position, direction and horizon settings. Each replay held the inputs for 32 ticks, then reversed velocity, advanced the observation and changed the horizon. No weights or gains were fitted. Seed for the held inputs was 61841. The reference assumes constant velocity over each projection.

| Window | Latest position alone | Exact arithmetic with two ticks of delay | Frozen twist, exact sum | Exact product, frozen adder | Both frozen |
|---|---:|---:|---:|---:|---:|
| Before reversal, ticks 24–31 | 0.213 | 0.000 | 0.002 | 0.027 | 0.027 |
| First four ticks after reversal | 0.190 | 0.254 | 0.180 | 0.265 | 0.266 |
| Ticks 4–11 after reversal | 0.190 | 0.000 | 0.004 | 0.027 | 0.028 |
| Settled after reversal | 0.190 | 0.000 | 0.003 | 0.028 | 0.028 |

Values are RMSE in normalized vector units against the current exact projection. All nine frozen compositions improved over the latest position after settling (0.021–0.033 RMSE). Replacing either part shows the adder dominates residual error here. The delay-matched exact reference reproduces most of the early reversal error, so the timing of the assembled circuit accounts for much of the transient without invoking bad weights. This probe does not establish how the circuit behaves under continuous acceleration or under changing density.

Reproduce with `node volumes/frozen-anticipation.cjs /tmp/frozen-anticipation.json`. [Raw inputs and errors by tick](../../volumes/results/frozen-anticipation-2026-12-11.json.gz).
