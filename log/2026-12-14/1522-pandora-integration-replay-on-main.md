## 2026-12-14 15:22 — Pandora integration replay on main

Queue 206. Main 337d78c2 has the same tree as ba556e60 from PR 420,
after the PR 419 consolidation at 4c933c4e. L208 predicts that each
intervention should reach torque and pose. A controller bypass could
produce movement while leaving forces unchanged under a cut.

The first clean worktree attempt lacked the local dish checkpoint.
Linked the existing ignored dish environment locally and ran

~~~powershell
python -m pandora verify biped/results/pandora_growth_02 --goal "Use Pandora to grow a walking humanoid"
python -B -m unittest -v pandora.test_creature
python -B -S -m unittest -v pandora.test_pandora pandora.test_migration pandora.test_hive agent_shelf.test_compose
~~~

The saved pressure choice drove fresh closed-loop physics. All 12 trials
(11, 29, 47 × four arms × 50 decisions at 40 ms) reproduced the
[full trace digest and measurements](../../biped/results/pandora_growth_02/evidence.json).
Peak absolute motor differences in Nm, in seed order, were 10.83, 5.82,
9.17 for motion instead of pressure, 6.12, 3.08, 6.13 for the intergroup
cut and 6.12, 3.08, 6.12 for the relay disconnect. Pose changed in all
nine pairs. The adapter scales contact by 30 and velocity by 5 before
tanh, then scales clipped field drive by 34% of motor range. The harness,
scaling and sampling are supplied. This checks influence on the supported
body only. No new planning call, walking score or density transfer.

Two physics tests passed including rejection of bypass and altered records.
The 21 offline tests passed. Pandora CI now exercises both suites with
fixture decisions. The full saved-run audit still needs the local model.

Branch survey at 337d78c2. The spark and reserve code at c18550cc and
blind assembly at 1f72d2a9 already match main. Keep the 5693a179 and
578ab4f9 source branches for provenance. Their tip files are present.
Keep 14fd7150 as recovery material until its historical hosts have a
current consumer. Leave 22f669d1 stopped by owner. Queue 176 and 190
have separate owners. No toy or shelf readiness change in this pass.
