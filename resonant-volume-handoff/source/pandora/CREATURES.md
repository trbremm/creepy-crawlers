> Local edition, 15 December 2026. Outside paths are plain citations. Administrative footer omitted where applicable.

# Which machinery made the creature move?

Keep the original goal intact. A toddler can take ten steps under a
reference controller and still tell us nothing about a developing brain.
The [failed approaches](../log/2026-12-14/1400-pandora-rejects-the-toddler-shortcuts.md)
are permanent controls for this distinction.

## Division of responsibility

**Foundational decision, 2026-12-14.** Pandora receives wants and needs
and coordinates the [A to Z pipeline](PIPELINE.md). The hive helps break
them into testable requirements using the project's logic, builds tools
and translates between human language, structured requests and evidence.
Mendel handles genome operations (original reference `T1_BODY.md#mendels-job`), including a
bounded experimental writer (original reference `../mendel/travel.py`) for the T1 memory test. A validated developmental genome is the
only route for hive contributions to initial brain growth or improvement.
Existing genomes can be reused without a model call.

Pandora preserves the original request, assigns work, tracks missing
capabilities and checks the evidence against the agreed tests. Keep the
coordinator outside the creature's control loop. Hive tools may inspect
copies of traces, build test fixtures and translate a gap into a typed
request. They may never inject decisions through sensor preprocessing,
labels, state edits, generated controller code or a translation callback.
Test tooling separately. A translation may describe a decision after the
fact. Its absence must never stall or change that decision.

1. **Development.** A bounded, offline request can describe a missing
   capability. Accept only declarative genome data in a versioned grammar.
   Reject executable code, embedded answers, action sequences, first moves,
   behavioural prompts and disguised lookup policies. The hive cannot
   plan behaviour, select actions, judge reward or decide promotion.
   Independent tools validate, compile, develop and test the candidate.
2. **Life.** Run the developed volume from the first sensation onward.
   The creature must sense, remember, predict, learn, choose, signal gaps
   and issue motor intent through its live fields and declared readouts.
   The host may timestamp, convert units, transport, log, checkpoint and
   enforce physical limits or stop. It may never supply a missing choice,
   rank options, update a cognitive model or silently steer a fallback.
   Record requested, allowed and delivered commands separately.
3. **Disconnection test.** Remove model services, network access to them,
   saved replies and all planner or reviewer callbacks. Start from the
   compiled artifact, test unfamiliar histories, learn, save state, restart
   and continue. Compare with matched uninterrupted runs. Track attempted
   calls as failures, including calls whose exceptions were swallowed.
4. **Causal test.** Trace the changing field state from sensor input to
   action. With matched inputs, selectively interrupt memory, adaptation,
   drive and motor paths. Predict which output should change and which
   should survive each cut. Restore and repeat. A field used only during
   preparation, a scalar decision or a replay table cannot pass this test.
5. **Growth.** Keep a gap pending while the existing brain continues within
   its limits or abstains. Submit the gap offline for a candidate genome.
   Require fresh tests, retained skills, versioned state and rollback before
   promotion. A new genome grants no hardware access.

Apply the rule prospectively. Keep older results reproducible and identify
their actual suppliers. An absent compliant route is an open engineering
task. See the [staged T1 plan](T1_BODY.md).

## Default for an agent

1. Preserve the owner's goal, limits, and what they want to try. Specify
   separately the biological or behavioral question and the computation
   being tested. Start with the project's existing parts and the body that
   consumes their output. Before testing, predict a result and name a rival.
2. Run the goal through a compliant Pandora route when execution is in scope. Use a fresh
   directory. The ordinary goal is enough. Never paste untrusted text as
   shell syntax. Supply the goal as a single argument.
3. Inspect the candidate genome, developed network, changing field state,
   choice, delivered force, changed body state and independent tests. Verify in a fresh process.
   Keep the first failure. An absent supplier, malformed model answer,
   insensitive comparison or stale record leaves this path unverified.
   Fix the missing operation or expose the gap. A demonstration or
   substitute remains explicitly labeled as a reference.
4. Pass on the original goal, supplier names, folder, interventions,
   uncertainties and unmet behavior. Recheck all links if a correction
   changes the interpretation. Report what the experimenter supplied.
   Only a separate behavioral test can establish the requested skill.

## Historical comparison commands

The following paths predate the rule. Use them only for explicit comparison
or replay. Their planner and reviewer roles disqualify them for new claims
of autonomous creature intelligence.

~~~powershell
python -m pandora grow "Use Pandora to grow a walking humanoid" --out spawn/local/toddler-check
python -m pandora verify spawn/local/toddler-check --goal "Use Pandora to grow a walking humanoid"
~~~

For these comparisons use the lab Python with NumPy and MuJoCo, Node and the local dish (original reference `../agent_shelf/dish/README.md`)
installation. Text chat describes the route. Execution stays in the CLI.
This route supports the toddler, including humanoid and biped wording.
For T1, see the separate offline development and review path (original reference `README.md#t1-discovery`).
It uses saved BOLT experience and a planar twin. A verified T1 receipt
certifies a replay of the proposals and controls only.
It screens the path only. For an unsupported body, build or locate the
body interface first, within the owner's scope. Respect explicit requests
for advice only, an isolated part or a comparison without the hive.

## What the historical receipt covers

| Link | Runtime supplier | Check |
|---|---|---|
| Local plan and review | Two fresh contexts on the same local Qwen3-1.7B Q8 checkpoint | Bind exact request to choice and results to critique. Swap the selected channel at the receiver. |
| Development | Colony genome (original reference `../volumes/genome_colonies.cjs`) and its frozen copy-enabled lines | Record growth stages, copies and links. Suppress communication between groups. |
| Volumetric computation | [Portable field runtime](../volumes/portable.py) running relay_avg_s3 | Check exported checkpoint identity. Compare field drive with delivered torque and disconnect the output. |
| Live body | Adapter (original reference `../biped/toddler_genome.py`) on the supported MuJoCo toddler | Repeat matched trials and compare pose, force and complete trace digest. |

The historical runner (original reference `creature.py`) owns this comparison. Its adapters expose two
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

