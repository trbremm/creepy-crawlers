# When effort goes unanswered

[Prediction](../log/2026-12-16/0000-t1-effort.md) · [Mendel](../mendel/effort.py) · [Volume](../volumes/effort.mjs) · [Parent](parent.json)

T1 SB-978B, PC-hosted volume, hive disconnected. Four nominal 25-second open windows capped at 20 units. Same saved state from the previous shoebox trial each time. Physical pose and contacts were uncontrolled. All started by requesting 156°. No information about the box went into the genome.

|Run|Effort fatigue|Powered s|Below 1 cm/s under power, s|Longest such spell, s|Integrated speed, m|Final 10 s integrated, cm|
|---|---|---:|---:|---:|---:|---:|
|[1](run-1/assessment.json)|on|24.57|11.88|1.62|0.724|8.16|
|[2](run-2/assessment.json)|off|25.00|21.68|18.40|0.171|0.064|
|[3](run-3/assessment.json)|off|25.11|20.78|18.48|0.216|0.137|
|[4](run-4/assessment.json)|on|25.02|14.27|2.92|0.566|9.37|

Intervals use the next speed sample. The ordering by longest spell also held at 0.5, 2 and 3 cm/s. Odometry includes noise, slips and rocking. Two trials each cannot establish generality. In the last ten seconds both active runs still spent over seven seconds moving slowly under power. Avoidance, navigation and escape remain open.

## What was supplied

Applied roll magnitude minus measured speed, clipped at zero and scaled by the existing drive, is a proxy. Command units are not calibrated ground speed. Positive projection of each signed bent bond onto applied effort determines how quickly its existing familiarity trace saturates. This biases subsequent deformation through the normal tissue dynamics. The supplied rate is 1.5, zero in controls. Missing roll or velocity ports suppress this addition. No heading or reversal instruction is written. Signed geometry, the volume and the existing motor field supply the action.

## Where the change survives

Fork immediately before the longest powered slow spell in each trace. Feed identical recorded sensations and motor feedback to both forks. Enable fatigue throughout versus disconnecting it. Compare with enabling only the first or the largest deficit frame. Neither single exposure changed the rounded endpoint command in any run. The peak alone changed one sign in run 2. After each full comparison, disconnect the coupling on both forks and feed identical synthetic quiet for 30 seconds. Then freeze seam learning and transplant only the disconnected signs into the active fork for a further two seconds. Angles below are degrees.

|Trace|Full endpoint gap|Quiet gap|Different signs after quiet|Active / transplant / disconnected|
|---|---:|---:|---:|---|
|[1](run-1/probe.json)|16|19|2|142 / 161 / 161|
|[2](run-2/probe.json)|18|20|17|136 / 116 / 116|
|[3](run-3/probe.json)|5|5|10|145 / 150 / 150|
|[4](run-4/probe.json)|30|18|4|143 / 161 / 161|

The effect survived relaxation of the bend differences below 0.0002 in Euclidean norm. Which seams changed mattered. The number of switches alone was a poor indicator. These are replay interventions, with no alternate physical trajectory.

## Reproduce offline

    python -m pandora verify frankenbolt-effort
    python -m pandora.effort_analysis frankenbolt-effort 1 2 3 4
    python -m pandora.effort_probe frankenbolt-effort 1 2 3 4

Each run directory holds window-01.jsonl and the corresponding checkpoint window-01.json. The request card binds the full genomes in run order. All 957 recorded intents and four end states reproduced. Restart and the original control matched. The first setup failed before rolling due to a missing local import, then succeeded after correction. The initial post-stop sampling interval after run 1 did not confirm rest. The next connection confirmed quiet, then a baseline spike aborted before rolling (baseline-2). Longer settling was recorded for subsequent runs, all ending with five quiet samples. No default brain, production memory or firmware changes.
