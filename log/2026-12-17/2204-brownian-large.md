## 2026-12-17 22:04 — BrownianMotion, ten times as many siblings

Owner request “just put that in an happy-accidents log. Go another run, larger”.
Lab 244. Lookup L220 and the [first panel](2156-brownian-motion.md) suggest
measuring against the simultaneous memory cut. Prediction before running:
more than half of 120 new draws peak after tick 39 in the first 160 ticks.
Fewer would weaken the first impression. Then try the same pulse along +y,
keeping prior history. Look for quiet cases, speed dips and reversals too.
No selection for skill. Preserve all draws before inspecting extremes.

### What happened

Stock peaked on the last moving sample both times. On fresh genomes the
first peak was late in 94/120 (32/38, 26/38 and 36/44 by cloud).
The second was also late in 94/120. Of these siblings 93 peaked late
twice, 25 immediately twice. Only 1814 (late then immediate) and 1909
(immediate then late) differed. Both still had over 14° of separation
at tick 159. Direction and history are confounded. Reverse the order
and compare with fresh starts before calling timing a stable trait.

Late peaks added at least 1° in only 31 and 35 cases respectively.
That descriptive threshold is exploratory. The two switches added just
0.269° and 0.0037° on their late trials. The biggest extra turn was
1890 on +y, from 47.18° to 54.64° in 0.6 s. Longest delays belonged
to 1828 (0.9 and 1.1 s). 1836 stayed below 0.44° on both pulses.

Sharpest single step in either window was 1851. At ticks 162–163 its
field input y crossed from +.00404 to −.01511 while x stayed negative.
Heading crossed the angle boundary from 173.53° to −144.44°, a 42.04°
turn. Requested speed rose from .02975 to .03076 m/s. The cut stayed
at 110.59°. The near-zero speed and angle-wrap explanations fail here.
The supplied adaptation and field dynamics suffice for the effect.
No claim of spontaneous intent or learned navigation.

### Replay and limits

    python -m pandora.brownian_peaks brownian-large
    python -m pandora.brownian_large fresh-large
    python -m pandora.brownian_peaks fresh-large

Same Windows, Python 3.13, Node 22.17 and unchanged worker as run 01
(8f189d99). Seeds 1801–1920 plus stock. Identical first 160 inputs
and stock outputs. Second pulse (0,.05) m/s on ticks 160–179, then
120 quiet ticks. Continuous lives, no noise or body feedback. Earliest
maximum absolute circular difference from the simultaneous memory cut
over 20–159 and 160–299. Late means after ticks 39 and 179 respectively.
Stored gzip JSON contains all inputs, genomes, zero-start marker, live
and cut rows, tick 39 checkpoint and endpoints. All 121 Mendel readbacks,
fresh process repeats and split restarts passed exactly, zero worker
network attempts, no failures. Fixed replay at one density. Open lead.

Codex assisted planning, code, execution and interpretation. Local runtime
without models. Council entry pending independent review, turns unknown.
As in 01, roster extension for validation only. Different gate, no trend.
