# Paired Atlas + thump | motion in a small patch

Retrospective on one physical pair. L220 suggests an independent position
check. Following L219, check the actual delivered commands before inferring
a sensory problem. Test whether apparent stillness coincides with little
drive or repeated drive and little displacement. A broad locator trace or
a prolonged stop would weaken the second explanation.

On the 16 stills, measure each centre horizontally from the adjacent
vertical tape at the same height, dividing by the visible ball diameter.
Check height against the top tape. From 7.519 through 28.828 video seconds
the blue light appears about 2-3 diameters outside the right tape and
3-4 below the top at the sampled instants. Some frames clip it. The pale
ball goes from about three diameters inside the left line to just outside
at 12.505, back about two inside at 14.997 and near the lower left junction
at 28.828. The tape is an external reference. No evidence either senses it.
Stills miss excursions. Matching the early long traverse then confinement
suggests blue is Yang. No identity marker or shared video clock confirms it.

Use elapsed seconds from each first sensor sample independently. Yang
moved 88 cm by locator from first to last sample in [2,8). In [10,32)
57 samples spanned just 10 by 9 cm, endpoints 5.4 cm apart despite 1.01 m
of integrated speed. The latter includes noise and possible slip. Of 40
sent commands (motor 21-27), 39 were in [90,270] degrees. At 22.15 s
318 degrees replaced 135, then 172 followed 0.26 s later. These are
device headings. The log stops at about 48 s, cause unknown. Shifting to
[15,35) still gives 40/41 and 12 by 6 cm. Yin has no equivalent locator
in these packets. His 61 frame angles in [10,32) split 34/27 across those
halves. Never equate the two devices' coordinate frames.

Recheck locally with the Yang pair file and Yin window as arguments.
Raw recordings remain private.

```python
import json, sys
import numpy as np
for path in sys.argv[1:]:
    with open(path) as f:
        rows = list(map(json.loads, f))
    a = [r for r in rows if r["event"] in ("sample", "frame")]
    zero = a[0]["host_t"]
    for lo, hi in [(2,8), (10,32), (15,35)]:
        b = [r for r in a if lo <= r["host_t"] - zero < hi]
        if b[0]["event"] == "sample":
            p = np.array([r["sample"]["position"] for r in b])
            t = np.array([r["host_t"] for r in b])
            s = np.linalg.norm([r["sample"]["velocity"] for r in b], axis=1)
            print(np.ptp(p, axis=0), np.linalg.norm(p[-1]-p[0]),
                  np.sum(np.diff(t)*(s[1:]+s[:-1])/2))
            ids = {r["frame"] for r in b}
            c = [r for r in rows if r["event"] == "command"
                 and r["sent"] and r["frame"] in ids]
            h = [r["heading_degrees"] for r in c]
            print([(round(r["send_t"]-zero, 2), r["motor"], r["heading_degrees"]) for r in c])
        else:
            h = [r["angle"] for r in b]
        print(lo, hi, len(b), len(h), sum(90 <= x <= 270 for x in h))
```

Atlas predicts velocity from earlier motion and drive (volumes/partner_atlas.mjs).
Test whether retaining the outcome across several commands helps the volume
distinguish unproductive pressure from exploration. In simulation compare
against unchanged twins at matched effort. Measure time to get two diameters
clear after contact, distinct floor area visited and false retreats on open
turns. Use true positions only for scoring. No confirmed contact, learned
room map or demonstrated fix here.
