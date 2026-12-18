# Read a memory twice

From the repository root with Python, NumPy and Node 22.17 or compatible,
use a new filename. The default makes two requests to the same pupil.

```
python -B -m pandora seam --reader reread --edits E1 W1 E0 --out after.json
python -B -m pandora seam --state after.json --wait 257 --returns 1
python -B -m pandora seam --state after.json --cut
python -B -m pandora seam --reader reread --audit
```

Expect 1 1 0 / 1 0 1 / 0 0 0 on each intact request. Each triple
gives east and west before an edit and the target (0 east, 1 west),
most recent first. Change E1 to W1 and try again. A repeated answer
alone proves little. The examiner also checks the physical state and
the ability to take a later write against an equally old silent twin.

## Reproduce the comparison

```
python -B -m pandora.reread FRESH_FOLDER
python -B -m pandora.read_gate FRESH_FOLDER
python -B -m pandora.read_damage
python -B -m unittest pandora.test_reread
```

Use the same new folder for the first two commands. Compare its JSON
files with this directory, and the third command with ../reread-damage.json.
The latter uses the prior contact-memory checkpoints. The two fixed
schools in report.json explicitly protect the probe in the examiner.
Their bare motor checkpoints have no learned gate. Only the learned
files include a trained gate. In gate.json, protected denotes the
pupil's chosen setting, erode disables protection. The field comparison
includes every contact and wave coordinate. No test labels enter recall.
The [log](../../log/2026-12-18/1421-seam-reread.md) describes training costs and limits.
