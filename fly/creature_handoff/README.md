# Blind custom-creature handoff

The lantern fly is a fixed-body test of whether a fresh agent can turn a creature brief into a runnable behavior and replace one privileged input. The brief, live criteria and controller contracts are in [API.md](API.md). The two arms receive the same flight body, frozen eye and motor board, development worlds and time budget. The method arm also receives [METHOD.md](METHOD.md) and copies of the repository's agent and school guides. This tests the added value of that guidance on a prepared kit. It does not test designing a new body, creating a complete nervous system, or making a reaction school from scratch.

## Run a round

Use Python 3 and Node.js. From the repository root, create a private supervisor folder outside any worker workspace. Commit to one private case seed before assigning work. Publish the printed SHA-256 digest and keep the case file and seed private until every submission is frozen.

```powershell
python fly/creature_handoff/benchmark.py seal <private-folder>/holdout.json --seed <private-integer>
python fly/creature_handoff/benchmark.py prepare <new-worker-folder>
python fly/creature_handoff/benchmark.py prepare <another-new-worker-folder> --method
```

Give each worker an isolated copy of its packet and start a fresh session with no inherited conversation or access to the repository, other workers, supervisor files or preflight controller. Keep model version, effort, tools and resources equal. Use the same kickoff prompt in every session.

> Open API.md. Build and submit the lantern fly within 45 minutes and at most three development invocations. Read any companion instructions supplied in this packet and use only this workspace. Make one final submission of pilot.cjs, sensor.cjs and NOTES.md.

Use at least three independent fresh sessions per condition for a first comparison. Randomize which sessions receive the method packet and balance any host or model differences across arms. Record model, elapsed time, development invocations, and submission status. The packet assumes cooperative participants and workspace isolation provided by the supervisor. The development budget is tracked by the supervisor.

Freeze one submission per session before disclosing or running any holdout results. Copy the three files to a supervisor location and run the canonical evaluator on each. A missing file, execution error or timeout counts as a failure to deliver a runnable creature. Retain the output or error for that session.

```powershell
python fly/creature_handoff/benchmark.py score <frozen-submission> <private-folder>/holdout.json <private-folder>/result-01.json
```

The evaluator copies only the two submitted controller files into a fresh canonical runtime and prints hashes for all three submission files and the holdout. Run submitted code in a disposable supervisor environment if you need to enforce file isolation. The code runs as ordinary local JavaScript.

## Interpret the results

Report the number of sessions assigned, submitted, runnable and qualified per condition. A qualified submission needs at least 10/12 hungry visual passes, 12/12 sated visual passes, 24/24 visual flights within the flight envelope, and at least six matched hungry passes where the quiet port fails. Include the oracle and quiet scores and the reported scaffolds for each submission. Compare the number of development attempts and whether the notes correctly locate the first failure if both arms reach the same live bar.

The **oracle** supplies current horizontal unit bearing from simulator position. The **visual** reader inherits that two-number port and sees only the retinal ring and tick interval. The **quiet** arm writes zero at the same port. Use the same pilot and all other fixtures across the three arms. The matched hunger variants start in identical worlds. The 12 scenes combine three frozen flight checkpoints, two contrasts and physical reflections. Six include a steady distractor, with clutter alternating by checkpoint and contrast. Those scenes measure each submission and are not independent agent runs.

This benchmark deliberately leaves the supplied hunger signal, simulated retina, height and self-flow interfaces, five-adder board and wing hinge in place. The result can establish replacement of one bearing scaffold. It cannot establish an entirely scaffold-free creature.

## Preflight

The supervisor-only [reference controller](preflight/) checks that the task is reachable and the ablation removes a useful signal. Never include it in a worker packet. Use seed 72601 only for the public preflight, with a different private seed for a blind round.
