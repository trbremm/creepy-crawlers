# Does a shared pen learn the joint bearing?

Lookup found no direct Compass ink lesson. Reuse the acknowledged line
from [the twin port](../2026-12-18/2354-compass-cord-port.md) and the
isolated comparison in pandora/compass_dialogue.mjs. Prediction was that
the private heading rewards might cancel in the shared line. A late gain
over frozen hands and shifted bearings would challenge that.

Run python -m pandora.ink_audit YIN_TRACE YANG_TRACE locally on complete
reverse Cord logs from birth. The original sensor histories stay private.
Replay matched actions, bearings within a millionth of a degree and
integer light proposals across 7943 Yin and 11761 Yang commands.

Yin had 1223 acknowledged frames and both hands received 1223 lessons.
Compare directed stroke cosine against the joint commanded bearing at
creation, scoring a dot as zero. Each hand was rewarded against its
private angle. Frozen sets pen learning rate to zero with the same noise,
acknowledgements, RGB and actions. Shift rotates headings by 89 within
each window. Neither control produces a new physical trajectory.

| Frame selection | Actual | Frozen | Shift |
|---|---:|---:|---:|
| First 200 | -0.142 | -0.257 | -0.037 |
| Last 200 | 0.671 | -0.094 | 0.008 |
| All | 0.359 | -0.172 | -0.023 |

Yang acknowledged 2695 light frames. The host relayed RGB on 7933 Yin
and 8998 Yang samples. Removing one peer packet before every tenth
eligible decision changed proposed device RGB on 179/179 Yin and
133/133 Yang probes. Average absolute channel changes were 1.96 and
3.26 units of 255. Next choices changed on 3 and 3. Yang issued 78 and
77 inquiries in two minute windows immediately before and starting one
second after the last peer sample. Direct input wiring can explain a
response. This does not establish a learned code or optical sensing.

Yin used 16 and Yang 14 of 16 sensory addresses. Every fifth inquiry
starting at the first, zero both sides' directional contacts for one step
while preserving phase and choice state. Joint bearing moved over five
degrees on 32/112 and 68/156 probes, over thirty on 2 and 16. These are
within-session movement associations. The test cannot establish a map.
Next challenge the pen with new headings and time-shift the peer stream
while preserving its brightness and availability.
