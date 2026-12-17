# When an old diagnosis points to the wrong place

Freeze before dispatch. Reuse L214, the paired six-case study and the real
Astra ranker. Test the value and cost of acting on one retrieved incident.
This is a synthetic fault isolation task. The archive fixtures model a project
overgeneralizing a correct past repair. They make no claim about real hardware.

The seed in bench.py fixes twelve ten-stage permutation circuits. One bad
stage inverts one output. A prior build produces the same terminal error
with either the same inversion or one elsewhere. Correcting a wrong stage
can repair the terminal result while leaving an internal error. Require
whole-trace repair, including the first bad output. Stages and lanes start at one.

Three independent fresh Codex agents, one session each, one fixture packet
each, no conversation inheritance. Conditions rotate by (zero-based agent +
case) mod 3 in order none, aligned, stale. Same circuit in each arm.
One matched note retrieved by Astra from synthetic incidents mixed into the
December 16 archive for aided trials. No notes visible in unaided trials.
No role prompt, human steering or interim answers. Isolation by instruction.
Inspect up to three stage boundaries (both ends) per case. One final submission.
No inspection required. No free retest. Use 0:0 for unknown. Preserve all trials.

Primary: exact location and lane, verified by applying the submitted correction
and comparing every stage to healthy traces on all four basis vectors.
Secondary: total inspections per condition, correct after at most one inspection,
and whether observations uniquely identify the correct repair (enumerate all
40 stage/lane faults consistent with the final output and inspections).
Report stale cases where probes exclude the old explanation, uniquely establish
the new one and the agent submits it. A lucky answer alone cannot establish
rejection. Count direct repeats of stale advice and final-output-only repairs.
Report by agent as well as by case. Record unasked cases as misses.

Prediction: aligned notes reduce inspection count against no notes without
lowering repair count. Stale notes cost probes or repairs. At least one agent
will both benefit on aligned cases and overturn a stale diagnosis with evidence.
A tie on effort and accuracy challenges any gain. For an individual compare
their four aligned vs four unaided trials (different cases, descriptive only).
Do not generalize from this small constructed set to general coding skill.
No test of superiority over other rankers. Historical claims are supplied,
not discovered by Astra. A negative result is still a result.
