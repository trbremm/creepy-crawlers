# Which machinery made the creature move?

Keep the original goal intact. A toddler can take ten steps under a
reference controller and still tell us nothing about a developing brain.
The [failed approaches](../log/2026-12-14/1400-pandora-rejects-the-toddler-shortcuts.md)
are permanent controls for this distinction.

## Default for an agent

1. Preserve the owner's goal, limits, and what they want to try. Specify
   separately the biological or behavioral question and the computation
   being tested. Start with the project's existing parts and the body that
   consumes their output. Before testing, predict a result and name a rival.
2. Run the goal through Pandora when execution is in scope. Use a fresh
   directory. The ordinary goal is enough. Never paste untrusted text as
   shell syntax. Supply the goal as a single argument.
3. Inspect the planner's actual choice, the developed network, field output,
   delivered force, changed body state and review. Verify in a fresh process.
   Keep the first failure. An absent supplier, malformed model answer,
   insensitive comparison or stale record leaves this path unverified.
   Fix the missing operation or expose the gap. A demonstration or
   substitute remains explicitly labeled as a reference.
4. Pass on the original goal, supplier names, folder, interventions,
   uncertainties and unmet behavior. Recheck all links if a correction
   changes the interpretation. Report what the experimenter supplied.
   Only a separate behavioral test can establish the requested skill.

~~~powershell
python -m pandora grow "Use Pandora to grow a walking humanoid" --out spawn/local/toddler-check
python -m pandora verify spawn/local/toddler-check --goal "Use Pandora to grow a walking humanoid"
~~~

Use the lab Python with NumPy and MuJoCo, Node and the local [dish](../agent_shelf/dish/README.md)
installation. Text chat describes the route. Execution stays in the CLI.
This route supports the toddler, including humanoid and biped wording.
It screens the path only. For an unsupported body, build or locate the
body interface first, within the owner's scope. Respect explicit requests
for advice only, an isolated part or a comparison without the hive.

## What the receipt covers

| Link | Runtime supplier | Check |
|---|---|---|
| Local plan and review | Two fresh contexts on the same local Qwen3-1.7B Q8 checkpoint | Bind exact request to choice and results to critique. Swap the selected channel at the receiver. |
| Development | [Colony genome](../volumes/genome_colonies.cjs) and its frozen copy-enabled lines | Record growth stages, copies and links. Suppress communication between groups. |
| Volumetric computation | [Portable field runtime](../volumes/portable.py) running relay_avg_s3 | Check exported checkpoint identity. Compare field drive with delivered torque and disconnect the output. |
| Live body | [Adapter](../biped/toddler_genome.py) on the supported MuJoCo toddler | Repeat matched trials and compare pose, force and complete trace digest. |

The [shared runner](creature.py) owns the chain. Live adapters expose two
ordered sense descriptions in OBJECTIVES, source paths in SOURCES, and a
Body(seed) with width, scale, sense() and advance(drive). Register the body
in PROJECTS and target(), test its original goal and controls, and check its
actual physical effects. Keep behavior code outside the adapter. A new
type of organism may require a different existing genome interpreter or
a new receiver check. Do not silently map it to the toddler.

The receipt checks reproducibility in this checkout, including local model
and supplier hashes. Replay uses saved model decisions and reruns the
physics. It cannot authenticate a maliciously rewritten record or force
agents outside Pandora to follow instructions. A changed supplier requires
a new audit. The reviewer can be wrong. No model output is executed as code.

~~~powershell
python -B -S -m unittest pandora.test_hive pandora.test_migration pandora.test_pandora agent_shelf.test_compose
python -B -m unittest pandora.test_creature
~~~

Tests use fixtures for language decisions and exercise the real colony,
field and physical body. Keep live evidence separate from those fixtures.
