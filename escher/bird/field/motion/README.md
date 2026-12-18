# Where did the bird go?

[Study and boundaries](../../../../log/2026-12-18/1145-escher-tracks-moving-bird-attributes.md) · [Recorded example](proof.png)

From the repository root with Node supporting --permission, Python, NumPy
and Playwright Chromium for the proof, replay into a fresh directory.

```
python -m pandora.escher_track_school --out run
python -m pandora.escher_track_pairs --folder run
python -m pandora.escher_track_depth --folder run
python -m escher.track_proof --folder run
python -m unittest pandora.test_escher_track pandora.test_escher_field
python -m pandora.escher_track run/frame-2.png run/frame-3.png run/frame-4.png
```

Swap the first two paths in the last command to reverse the observed
step. The command uses the recorded seed 11 checkpoint by default.
Offsets are from the centered view, right and down positive. Ports
are wing, eye and chest codes. A blank can have a forecast but no ports.
The paired scores count both changes, eyes only, wings only and neither
in that order. Compare depth.json with pairs.json using the trial index.
