# Can Chronos learn two transmission delays?

Prediction #333 at d9d489b7. L148 asks for delay and replay. L164
suggests refitting after a clock change, L13 a delay line. L09 and
Turing's 2124 indistinguishable specimens suggest pairing total loss
with complete substitution. Reuse 1733 two predictors, 1712 spontaneous
motion and the live Voice mesh. Expect two local coincidence sheets to
track independently delayed arrivals against motor activity. Test
static delays, changing delays, noise, missing and erratic samples and
recovery. Compare disabled alignment and frozen timing. Score the
original hidden half substitutions, not just lag accuracy. Charge
misses and false flags including transitions. A complete substitution
and a dead effort sensor can be observationally identical. Expect
uncertainty after repeated misses and no source identification there.
Development 11, previous 401/409/419 then fresh 503/509/521. No hardware.

Development 11. Learned (2,5) then (6,3), but withheld six of 32 hidden
replacements and initially reported five false replacements during
effort loss. Try passive sensitivity to ongoing mechanical vibration.
Add .03 of local boundary displacement to the pickup on every tick.
Keep the original pickup panel. Predict better confidence during real
substitution but expect jitter or noise confounds. No external pilot.
AllFirst replaces every commanded push during the first 1152 ticks
with identical external impulse. Require exact original-input equality
with effort loss. Freeze before both panels.

After the first two panels. The mount recovered all 102 steady and 95
shifted replacements on 503/509/521 but only 68 noisy. Five false
reports per pickup cut before mass decayed. Compare an additional arm
that learns background amplitude and typical response, withholds on
collapse and ignores the weak crossing in heavy noise. Expect improvement
with a silent cut and noisy hidden replacements, residual ambiguity if
the dead link itself carries noise. Test on untouched 601/607/613 with
new delay pairs. Keep the two earlier panels as recorded.

## Final panel

Untouched seeds 601, 607 and 613. After 3000 ticks of spontaneous
practice the learned body and effort transmission lags were (7,3),
(0,8), (2,6). After switching both links they ended at (1,5), (8,0),
(6,2). All matched the apparatus. On clean changes both channels
reported the new pair with confidence by the fourth outgoing pulse
on every seed. Simultaneous pulses share one update tick.

| Intervention | True substitutions | Reported correctly | False reports |
|---|---:|---:|---:|
| Normal self movement |0|0|0|
| Hidden replacements |97|97|0|
| Hidden with noise |97|97|0|
| Hidden after changing both lags |97|91|0|
| Every push replaced in first half |96|96|0|
| Effort absent |0|0|0|
| Body displacement absent |0|0|0|
| Random effort delay each tick |0|0|3|
| Failed effort link carrying noise |0|0|31|
| Every push replaced with noise |96|31|0|

Counts include the transition. Trials branch from the same three
physical histories. Held timing with the original sensor got 97/97
steady and 0/97 shifted. Without timing training the reader found
32/97 steady with 32 extras. On the vibration-sensitive pickup without
background adaptation, noisy hidden detection was 24/97 versus 97/97.
The reader still had 31 false alarms on a noisy outage, worse than
the previous mount's three. The new arm trades selectivity for recall.

During 96 commands under each fault, the final reader marked effort
unreliable 96 times under complete loss, 90 under jitter and 63 under
noisy loss. Body loss was recognized on 81/96. Each unaffected link
remained trusted. After clean link restoration, both were trusted for
all 97 subsequent movements. After jitter, effort stayed uncertain
for six more. Confidence is measured at motor contacts only. This
does not establish detection during rest or independent sensor faults
at individual sites.

## How to inspect it

Mendel fixes two banks of nine lag contacts, 0 to 8, shared across
eight addresses. Each aligns to a motor pulse at its own address.
The movement plane has a supplied one-tick physical transit. No imposed
transmission lag, fault schedule or hidden mask enters the reader.
A leaky coincidence update retains .75 of prior mass and reinforces
the first crossing. Peak address estimates delay. Peak mass and its
share of total evidence govern confidence (.18 and .6). A bounded
buffer waits for the full search interval. Reports cost ten ticks
from movement, including physical transit. The two predictors from
1733 train on aligned signals during practice and freeze thereafter.
Timing continues learning. Low confidence withholds reports. Raw
candidates are preserved and misses count.

The original effort-only pickup cannot distinguish total replacement
from failure. The inputs match exactly. The alternative mechanically
replays the Voice mesh, checks both displacement planes exactly and
adds three percent of the outer face displacement to the same pickup.
This is supplied sensory access. The final arm tracks local background
from the fourth smallest absolute sample across eight sites with a
16-tick smoothing constant. It ignores weak crossings above the noise
limit, ages missing timing evidence more slowly then, and checks for
collapse below one percent of learned response. These rules and
thresholds were supplied. Delay weights and amplitude estimates
adapt locally. Noise is uniform up to .0365 in either direction.
Jitter resamples a lag from 0 to 8 each tick. The first 1152 ticks
contain the fault, followed by 1152 for recovery and a scoring tail.

Physical histories come from the closed-loop 700-site simulation.
The synchronizer sees fixed causal streams in a separate restricted
process and has no vote on movement. Full substitution is constructed
by setting delivered effort to zero with identical displacement, as
verified by the physical hidden replay. No hardware, deployment,
independent verification or promotion. GPT assisted design and code.
Next compare noisy failure and genuine replacement with an independent
measurement of pickup health, keeping the six lost shifted events.

## Reproduce

    python -B -m pandora.synchrony --held --out held.json
    python -B -m pandora.synchrony --fresh --out fresh.json
    python -B -m unittest pandora.test_synchrony pandora.test_proprioception pandora.test_reafference pandora.test_embryo pandora.test_chronos pandora.test_chronos_score pandora.test_chronos_worlds

Compare parsed reports with fusion/synchrony. The held file retains
both earlier panels. Treat its final arm as exploratory. Fresh is
the evaluation of the final revision. Omit flags for development 11.
In each action row read processing tick, site, movement lag, pickup
lag and the two confidence flags. Subtract nine from processing tick
for the motor tick. The restart test cuts between a command and its
delayed signals. A wrong-address test rotates only the pickup.
