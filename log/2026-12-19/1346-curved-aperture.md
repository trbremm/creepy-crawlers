# Does a cone switch restore both root links?

Refs #812. Prediction before the crossover from e8d821d68, codex:gauss812.
The lab 339 handoff reports receiver loss. Growth brief suggested seam
auditing, which lacks this geometry. Reuse the curved inquiry worker and
its fixed question replay. Predict 25 to 50 restores both intended links
on frozen narrow trees. Check the reverse on frozen wide trees. A surviving
link at 25 limits generality. Restoring links need not restore reports.
Train the original six live schools and compare checkpoint hashes with
the recorded 31-fork runs. Hold all angles, thresholds and weights fixed
within a pair. Force 0,1,2,3 on all eight cases for matched energy and
phase and score free decisions separately. Preserve the exam controls.

## One receiver pair survived narrowing

In each score column the order is 25 then 50 degrees at exam. Each score is
out of eight. - means neither root link reached a receiver, + means both
intended children were found. No partial or crossed root pair appeared.

| Training cone | Founder | Root angle, radians | Links 25/50 | Forced 25/50 | Free 25/50 |
| --- | --- | ---: | --- | --- | --- |
| 25 | 11 | .20134 | -/+ | 1/1 | 1/1 |
| 25 | 29 | .23888 | -/+ | 1/1 | 1/1 |
| 25 | 47 | .20159 | -/+ | 1/0 | 1/1 |
| 50 | 11 | .33000 | -/+ | 1/1 | 1/1 |
| 50 | 29 | .32989 | -/+ | 1/1 | 1/4 |
| 50 | 47 | .06163 | +/+ | 1/4 | 1/4 |

Widening restored both root receivers for 3/3 narrow-grown trees without
a free score gain. Narrowing lost both for 2/3 wide-grown trees. Founder
47 kept both but fell from four to one even under identical inputs. It
reported class 4 eight times at 25. The global cone affects every fork.
This rules out root disconnection as the only possible explanation. Next
hold the root open while narrowing descendants alone on this checkpoint.
Straightening restored or preserved both root links in all six at 25.
Three paired founders, not six independent samples. Familiar cases only.

## Replay and limits

Run `python -B -m results.2026-12-19.aperture` from the repository root.
See [per-arm results](../../results/2026-12-19/aperture.json). Wall time
157.32 s on a shared machine. A sparse checkout first lacked fly_field.js.
Include docs/fly and docs/memory for Mendel along with genome, mendel,
pandora, volumes and the [reference](../../results/2026-12-18/1858-curved-inquiry.json).

All six 24,000-lesson live retrainings matched reference hashes. On the
original cones, rows and audits matched for free, straight, flat, deaf,
rested and noisy exams. Pandora checked saved state equality after exams.
Each matched exam also replayed identically in a separate offline process.
The geometry audit measures link availability independently of use.

Voice clears displacement, velocity and load at every pulse. There is no
free-running oscillator. Match phase by pulse reset, tick count and order.
Each forced touch sets one input velocity to one plus the specimen bit.
Sum of squared input velocities per case is 4,7,7,10,7,10,10,13 in both
arms (68 total). This is an input energy proxy at fixed mesh and clock.
Free choices need not have equal input energy. The cone is a geometric
acceptance rule without an optical power model. Lookup L233 motivated
separating the received signal from the decision.

Codex supplied this comparison. The existing Mendel cards differ only in
cone. The volume grew its own tree under the supplied split and hinge
rules. The external fixture supplied specimens, forced touch order, scoring
and reward. No LLM took actions. No pool verdict. Other training controls
(root-only, fixed, sham and rigid), schedule permutations, fresh cases,
density with jitter, body transfer and compiler qualification remain open
for an independent full pass.
