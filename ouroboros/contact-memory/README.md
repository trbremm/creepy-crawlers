# Which eye did you touch?

Start with two dark eyes. Touch the east or west eye without changing it,
then touch west in both. All visible facts agree. Save each silent volume
before asking for either answer. Use fresh filenames from the project root
with Python, NumPy and Node 22.17.

```
python -B -m pandora seam --reader memory --edits E0 W0 --returns 0 --out host.json
python -B -m pandora seam --reader memory --edits W0 W0 --returns 0 --out donor.json
python -B -m pandora seam --state host.json
python -B -m pandora seam --state host.json --donor donor.json --bank side --gaps 13 9
python -B -m pandora seam --state host.json --donor donor.json --bank facts --gaps 13 9
```

Each triple gives previous east and west values and the side touched
(0 east, 1 west), newest first. Watch the final digit change from 0 to 1
with side contacts alone. Change the pauses. Each read changes the contacts.

## Reproduce

```
python -B -m unittest pandora.test_contact_lab
python -B -m pandora.contact_lab FRESH_FOLDER
python -B -S -m pandora.contact_report
python -B -m pandora.contact_boundary
```

The lab writes seven comparisons per founder and saves the varied,
noops and grid pupils. Compare to this folder. The report and boundary
commands use this committed folder. Compare the latter with boundary.json.
The [experiment log](../../log/2026-12-18/1354-seam-meaning.md) explains the supplied addresses,
training splits and the failure on longer histories.
