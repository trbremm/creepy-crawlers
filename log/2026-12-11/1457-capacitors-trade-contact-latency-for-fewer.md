## 2026-12-11 14:57 — Capacitors trade contact latency for fewer glancing reflexes

Ran a capsule and position servo in MuJoCo using both impact
directions, three penetrations and three contact locations. There
were 18 fixtures each for quiet, glancing, intermittent and sustained
contact, and for joint torque disturbances with the sphere kept clear.
The touch-dropout arm repeated the 18 intermittent fixtures and masked
the first and third contact windows in the touch channel. Every sensor
sample was a 20 ms average over ten physics steps.

```sh
node walk/tentacle_toy/multi/sensory_capacitor_probe.mjs walk/results/tentacle_sensory_capacitor_20261211_confirmed.json docs/tentacle/sensory_capacitor_replay.json
```

The trace drove a frozen copy of the tentacle reflex. Touch was the
contact normal projected into the hinge's motion direction. Joint
load was the negative servo torque divided by the nominal distance
to the contact location. We measured requested commands with zero
motor acceptance or relief feedback, keeping the physics identical
for every method. All contact fixtures produced the planned number
of contact ticks (1 glancing, 8 intermittent, 14 sustained).

| Averaged touch and load | Glancing responses | Intermittent median | Sustained median |
|---|---:|---:|---:|
| Raw | 18/18 | 4 ticks | 2 ticks |
| Capacitor | 8/18 | 6 ticks | 4 ticks |
| Capacitor with reset | 8/18 | 8 ticks | 4 ticks |

All three fired in the away direction on all 18 intermittent and
18 sustained fixtures. Touch-only and load-only controls also
detected everything. The average matched touch alone on glancing
responses, and the plain capacitor's median delays were identical.
The reset clears after two consecutive ticks below the existing
stimulus deadband of 0.5. It gave no improvement on glances and
slowed intermittent responses.

| Plain capacitor sensor rule | Joint disturbance responses | Dropout median |
|---|---:|---:|
| Touch alone | 0/18 | 13 ticks |
| Joint load alone | 18/18 | 6 ticks |
| Average with load fallback | 18/18 | 6 ticks |
| Touch-confirmed load | 0/18 | 10 ticks |

For touch-confirmed load, present and sufficiently strong touch
allows averaging with same-direction load. During a flagged touch
outage, same-direction load is passed for up to six ticks after
the last touch confirmation. All four sensor rules detected all
18 intermittent contact fixtures with touch dropout. No tested
method fired on quiet fixtures or issued a wrong-direction command
on a contact fixture. Repeating the final run reproduced the raw
traces byte for byte.

The matched fixture supports the capacitor for temporal integration.
Touch-confirmed load gave some of the dropout benefit without
responding to pure joint disturbances. A live controller would need
a source for touch validity and a test with its commands fed back
into the arm physics.

[Raw results](../../walk/results/tentacle_sensory_capacitor_20261211_confirmed.json) ·
[Replay](../../docs/tentacle/sensory-capacitor.html)
