# Wake FrankenBOLT

Double-click **Wake-FrankenBOLT.cmd** in the project root on Windows, or run `python -m nursery` from there with Python 3.13 and NumPy. The launcher prefers the existing BOLT Python environment. The first launch creates a simulation under `~/FrankenBOLT/first`. Later launches open that individual. The browser uses a loopback server and has no radio controls. Keep one tab open. Each visible running tab requests steps. Pause it or close it and use Ctrl+C in the terminal to sleep. Every completed step is already saved.

For a new home, use a directory that doesn't exist yet. With no existing Python environment, install NumPy in a virtual environment first. [First physical contact](BODY.md) uses a separate fresh home and the original SB- BOLT recorder. **Leave that home untouched until the owner is present.** Opening an empty home with wake starts simulation. For hardware use create followed directly by observe. Never run wake between them.

## Browser toy

Open [The light rooms](../docs/frankenbolt/rooms.html) directly or from the site. The browser has its own individual per origin. Save rooms by name, or mirror the floor and lamp while keeping the learner. Storage is local to this browser. Use one tab. Clearing site data removes its individual and saved rooms. This lightweight port keeps 160 frames and 40 events. Use the Python nursery for archival journals, checkpoint files and organ transfers.

The JavaScript model uses the same 160 physics substeps, four-step clock output, forecast updates and shadow gates. The lamp falls by 15 lux per cm from its peak. At the right endpoint, 480 lux reproduces the default Python gradient. Jitter uses a different deterministic generator. The ice brush sets the model's grip coefficient to 0.018 to make slip visible. A stop prevents entry to its column. The observer schedules trials every 16 steps when using the pooled predictor or when a recent error exceeds 8 lux. A trial retires after 24 scored moves without a win. Manual controls in the development lab turn off automatic adoption. Run `python -m nursery.check_rooms` with Edge and Playwright for the website checks.

## Something to try

1. Watch 16 steps under the lamp. The clock reverses every four steps. The seed averages the change in light. Watch how the two directions cancel.
2. Choose **Start sign shadow**. A candidate gets the same readings. It makes a separate forecast for each accepted direction. After eight fresh movements, **Activate** becomes available if the candidate won both comparisons. Pause and inspect its organ certificate.
3. Wake it again. Keep the lamp fixed for one step. Now change **Lighting** to the opposite side. Wait for a turn. Does remembering help? Block the ball to keep the request and remove the movement. Try refusing movement instead.
4. To reproduce the timing experiment exactly, use another fresh individual with the original lamp. Activate at 24, then delay the reading for 24 steps. Choose **Try previous command**, wait 16 more and inspect the errors. This button tries a human-specified memory. The automated offline discovery experiment below derives the two-state table independently.
5. The development lab restores the last anatomy and its saved means while preserving the current age, recent command, clock and world. This is a new revision. For exact time travel use a checkpoint in a separate folder. The scrubber shows recent measurements alongside present memory. It never writes a past sample back into the learner.

## Rehearse a lifetime from the project root

~~~powershell
python -m nursery create ../Ada --seed nursery/seed.json --rng 17
python -m nursery simulate ../Ada --steps 16
python -m nursery shadow ../Ada
python -m nursery simulate ../Ada --steps 8
python -m nursery activate ../Ada
python -m nursery checkpoint ../Ada
python -m nursery inspect ../Ada
python -m nursery registry ../Ada
python -m nursery history ../Ada
python -m nursery replay ../Ada
python -m nursery wake ../Ada
~~~

`checkpoint` prints a unique path. Use `python -m nursery recover ../Ada PATH ../Ada-copy` with that .db file. Recovery verifies the SQLite image, checks the birth ID and replays the copy. Both copies have the same ID. Label the experimental branch by its path. Keep the whole original home including raw physical contact files. Recovery reconstructs the journal and birth manifest, leaving original external captures behind. A .partial file is never a checkpoint. Do migrations only on copies.

~~~powershell
python -m nursery inherit ../Ada ../Bea
python -m nursery simulate ../Bea --steps 16
python -m nursery export ../Ada ../direction.json
python -m nursery offer ../Bea ../direction.json
python -m nursery simulate ../Bea --steps 8
python -m nursery compare ../Ada ../Bea
python -m nursery question ../Bea ../question.json
~~~

Inheritance starts a new ID at age zero from the same **seed** and noise key. Export transfers learned means separately. Offer enters shadow only. Use activate or retire after inspecting the score. Compare reports the first differing common frame, including forecast or generation differences. History and registry retain the developmental events. Origin labels are provenance claims, not authenticated signatures.

## Where the computation lives

| Boundary | Executing path and limits |
|---|---|
| World | [life.simulate](life.py) supplies a linear lamp, uniform ±0.25 lux noise, optional 100 lux shade, clamp, interruption, missing and delayed readings. It alone sees position for lighting. One axis, fixed yaw. Gradient reversal changes the relation to the lamp. It does not simulate turning. |
| Body | [rocking.advance](../sphero/rocking.py) updates carriage and shell every 5 ms, 2 Hz carriage, grip 0.45. Signed motor pair limited to 30 by [hardware.motor_pair](../sphero/hardware.py). One simulated command drives 300 ms then releases 500 ms. Passive, expired and offline decline it. Blocked movement is accepted but physically clamped in the model. There is no physical motor path. |
| Life support | [store.py](store.py) commits one transition per transaction, or one complete stationary episode. [body.py](body.py) records host timestamps, light and yaw through the existing stationary recorder. Imports always count as recordings. No development during physical contact. The reader runs after disconnect. |
| Genome and nervous system | [Seed](seed.json) selects the supported founding policy. [genome.develop](../volumes/genome.py) compiles a four-cell ring. The scalar Runner checks three laps on start. A cached period addressed by age supplies pulses. A handwritten alternating drive translates pulses. The light forecast reads accepted direction, previous accepted direction when enabled and running statistics. It never steers. Yaw is recorded only. |
| Experience | birth.json stores identity, parent, seed, exact clock program and dependencies. life.db contains an append-only SQLite journal. Read seq, utc, kind, detail, inputs, state and frame in order. Each frame separates intent, signed request, motor units, receipt, timed raw rows, delivered light, forecast and error. The simulated position in cm is evaluator-only. Reported light and yaw are decoded measurements. Age counts observations. sim_ms, physical_ms and recorded_ms track different clocks. UTC measures writes, including batch commits after capture. |
| Development | The external experimenter selects a discrepancy and one of two allowlisted constructions. Replay fits on up to 160 recent frames with four moving increments held back. The candidate then freezes alongside a copy of the active reader. Both see fresh accepted movements, with at least two of each sign and eight total. Both mean absolute errors must improve strictly. The live reader continues learning separately. A failure remains in the journal. Manual activation occurs only between simulation commands. |
| Observer | [Local page](index.html) shows up to 160 frames and 24 events, lifetime storage, and the complete acquisition registry. Lab controls intervene on the same local life. Replay recomputes every transition and checks every frame and state. No executable plugin or external HTTP endpoint is needed. |

The journal grows with time. Keep disk space available and back up the complete stopped directory. The trusted local runtime expects its own database and the same project sources. It rejects incompatible birth formats and compiled clocks. It is not a tamper-proof archive. Python, NumPy, floating-point platforms and changed code can affect exact replay. UUIDs, host delivery, wall time and owner interventions vary. Simulation noise is keyed by age and seed. Sensor gaps invalidate both adjacent increments. Long histories influence adaptation because every accepted sample has equal weight.

## Connect a researcher

`question` exports at most 64 public frames, current forecast state, shadow evidence, available operations and a proposed packet. The world position and raw simulator substeps stay out. `offer` accepts a JSON file up to 4096 bytes with exactly contract, origin and memory. Copy the proposal object from [results/discovery.json](results/discovery.json) for the delayed organ. A null memory requests replay fitting. Otherwise supply the exported count and mean pairs. Version, operation, inputs, output and state layout must match [life.PORT or life.LAG](life.py). The two-state table is checked exactly and implemented as a previous-command lookup with neutral as an extra case. No packet can add a command, modify a limit or run code.

The missing ports are drift detection, deciding which question to ask, proposing a representation, calibrating its physical units and testing causal alternatives. Suggested experiments remain human instructions. The current research exchange is offline. It cannot grant motor privileges. The most useful next result would be a chooser that notices when sign stops working and asks for two equal present commands with different preceding ones. Try it first with independent lamp changes to catch a false attribution.

## Reproduce the evidence

~~~powershell
python -m nursery.check
python -m nursery.probe
python -m unittest nursery.test_contact sphero.check_hardware sphero.check_light_compass
python -m nursery.browser
~~~

Compare [continuity](results/continuity.json), [discovery](results/discovery.json) and the [research entry](../log/2026-12-14/0910-frankenbolt-nursery.md). The optional probe uses Node 22 and Git object ede5b6d78bd0c7b12c7da9a426e423d09b1a7957 from the [Ouroboros learner](https://github.com/trbremm/creepy-crawlers/blob/607258dea16d48deb7084b318d8cb095c67bc4f9/docs/ouroboros/learner.js). Fetch origin/main in a full clone if the object is missing. The browser check needs Playwright and Edge. The SDK decoding check needs the pinned hardware environment. All test homes are disposable. No physical first encounter is included.
