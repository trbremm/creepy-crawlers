## 2026-12-19 08:38 — Aster receipt comparison

Prediction for #681. Lookup found no direct receipt lesson. Reuse the
Dec 16 Aster split, first-action and silent controls, four restarts and
motor and freeze cuts. Expect shared source drift with identical board
hashes. Any changed output rules out an unchanged replay. Check the
first tracked request against its own source before calling it a pin.

### Source isolation

Run `python -B aster_681.py` from the repository root with the local
objects, Python 3.13 and Node 22.17.1. The script prints disposable
locations and keeps outputs there for comparison. No changes to
[archived records](../../frankenbolt-aster/request.json). The script
compares parsed JSON, with SHA-256 over Python sorted-key JSON.

The earliest tracked request is at c306b1258. The 15-file digest already
differs there. On a disposable copy remove only the Spark arm name from
pandora/aster.py and the Yang worker name from pandora/seam_births.py.
Both are outside the original [Aster comparison](../2026-12-16/1657-aster-consolidation.md).
Hashes below are prefixes. The script prints the full values.

| Inputs at c306b1258 | Source SHA-256 | Match |
| --- | --- | --- |
| Tracked | c1f37dfbce79 | No |
| Remove Spark only | b54fe5d82fcf | No |
| Remove Yang only | dae887408d59 | No |
| Remove both | dc396787f83a | Yes |

This reconstructs the exact hash of the normalized source list. It does
not identify an original Git commit or bind transitive dependencies.
Of those 15 files only the shared seam worker differs between the first
commit and 4ab0f71b0. Holding all other inputs fixed and substituting
that worker gives 879c6681f82c at 22ee19ba7, 646aa106f022 at b5cd6e249,
b52195823513 at the reported 9936b958a and 9770052977bf at 4ab0f71b0.
The discrepancy thus predates the reported revision.

The ten derived parent fields at 4ab0f71b0 separate into three groups.
Glands, timing, resonance and survival use dc396787f83a. Turtles,
turtles-port, planes, receptors and chart use c1f37dfbce79. Atlas uses
879c6681f82c. This is a dependency census. No child was regrown.
Preserve those distinctions when reviewing a child.

### Attempts and limits

The sparse Oppenheimer brief first lacked agent_shelf. After expansion
it suggested delayed Aster seams, a different question. The Librarian's
seebug-arbitration comparison changes a price signal and cannot recover
a source pin. Pandora growth matched generic restart practice only.
Initial archives lacked volumes.field_board and then fly_field.js.
A retry still used the old list. Git also rejected a later-only path.
Filter available files at each revision before extraction. No biology,
physical hardware or model in the simulation. GPT assisted source
reconstruction, scripting, interpretation and reporting. No additional
researcher or external model. Central Council metrics handled separately.

### Results

All three offline grows completed. The reconstruction matched all six
archived JSON records. The tracked first and current runs differed only
in request.source. All four board hashes agreed. No receipt was changed.

| Sorted JSON | SHA-256 prefix in all three runs |
| --- | --- |
| development | ff145702a6a7 |
| genome | b2d9dec8fccd |
| trials | 3bfe49eb152d |
| replay | f16b544bd977 |
| results | 8a60c4b150b0 |

Request JSON digests in reconstruction, first and current order were
5a3a3a79f121, 7c7ce7fd3ca0 and 93059341aff5. The archive comparison
used seeds 1–4 for development and 101–112 for the same eight-arm exam.
First actions agreed with Storm. Silent recovered Storm paths, travel,
stalls and coverage. Aster covered 6.75 squares and stalled 3.95 seconds
versus Storm's 6.166667 and 4.391667. Uncorrected covered the most ground.
Four fixed traces restarted exactly across 957 frames. Motor cut left
zero speed and freeze left zero writes. Forecast RMSE lost to baseline
on every trace (1.168140 vs 1.050340, 0.528400 vs 0.510818,
0.660828 vs 0.605598, 0.962292 vs 0.863219).

This settles the parent receipt comparison only. Current verification
against the old source still fails by design. Replay any child under
its own parent before contemplating new receipts. No fresh-world,
density, other-body, hardware or independent pool verdict.
