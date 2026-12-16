# Yin dreams of a shadow

A simulated Yin gets eight shadows. In one lifetime each tap arrives 600 ms after darkening. In another the delays range from 200 to 1,800 ms in shuffled order. The shadow lasts 1.2 seconds. Three seeds vary sensor noise, drag response and intertrial gaps. The same validated Yin genome and unchanged field run in both. Each motor command drives the planar free-roll twin and changes the next velocity. The synthetic accelerometer has quiet noise, weak horizontal movement and brief vertical taps. This is a simplified world without box walls.

## The dream

Fork the brain at the end of training. One copy goes straight to the test. Another receives the last four episodes of its own sensory packets again, including recorded roll feedback. Motor outputs during this replay go nowhere. The timing control moves just the vertical tap component inside those packets while preserving movement. The harness supplies replay and its timing. Yin has no new sleep mechanism or explicit forecast output.

At each test, two copies get matching stationary packets. One sees shade and the other sees light. Neither gets a tap. Each trace records the difference in requested headings in degrees at 100 ms intervals. Compare the mean at 400 and 500 ms against the average of the early (100 and 200 ms) and later (800 and 900 ms) means. The criterion requires a positive contrast and an advantage over variable delays for all three seeds. Even success would need more delays and transfer controls to establish anticipation.

## What happened

| Predictable training | Tap onsets detected | Replay pulses | Timing criterion before / after |
|---|---:|---:|---|
| Current ear | 4/24 | 0/12 | failed / failed |
| Projection bypassed | 24/24 | 12/12 | failed / failed |

The first result prompted the second test. Projection removes a dominant acceleration direction during movement. The vertical taps may dominate this quiet world. The filter helped in the earlier motor-heavy bench, so keep both tests. Bypassing projection restored reception but did not establish anticipation. With the normal ear, replay and scrambled replay produced identical timing contrasts in every seed. The variable delays also have a different mean from the fixed delay. No evidence here settles how a real box or a longer school would behave.

## Try it

Run from the repository root.

```
python -m pandora verify frankenbolt-yin-dream-study
python -m pandora grow "I will try to train him. But try that in simulation first" --body Frankenbolt --test yin_dream --out another-yin-dream
```

Compare trials.json with raw.json. Change the seed in a separate offline call to pandora.yin_dream.run to try a fresh world. Public trials start with fresh brains. Each arm checks its first paired replay checkpoint in a new process with the hive disconnected. No real motor, private checkpoint or remote model is required.
