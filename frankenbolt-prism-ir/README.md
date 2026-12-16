# Prism listens and sends

Both balls supplied velocity to separate local Prism workers. The motors
remained off. The host supplied zero roll, a constant dark light input
and a 100 ms integration grid. Each volume supplied the first action,
next IR request, learning and motor intent. No hive connection.

## Try it with awake robots

Run one command at a time from the root using a fresh output filename.

~~~powershell
.venv/Scripts/python -m pandora.prism_ir listen listen.jsonl
.venv/Scripts/python -m pandora.prism_ir native native.jsonl
.venv/Scripts/python -m pandora.prism_ir relay relay.jsonl
~~~

Listen polls BOLT alone. Native also sends on BOLT. Relay connects
SB-978B and SK-D4ED over Bluetooth and passes the emitted channel in
software on the next tick. Relay never sends IR or fabricates a bearing.
SPRK+ lacks a native IR interface. Both brains share the same validated
[genome](genome.json). Neither brain reads its partner's state.

## What reached the volume

The [adapter](../sphero/prism_ir.py) targets BOLT's secondary processor.
The default target replied bad_device_id. The secondary returned four
FF bytes. The SDK helper masks only four low bits. We decode the
[four registers](https://sdk.sphero.com/documentation/sdk-documents)
as separate bytes, distinguishing empty (255) and channel zero.
Presence reaches ir in front left, front right, back left, back right
order. A unique code reaches message. Multiple different codes leave
that scalar absent. Registers report snapshots, possibly repeated.

Mendel whole's existing sites receive those values. The Prism tissue
produces a byte and four binary outputs. The high three bits select
channel 0 to 7, the four outputs pass through unchanged. All four off
means silence. Only an accepted send supplies applied_ir on the next
bench tick. No channel has an assigned meaning. The inherited message
scale is 255, so channel differences are small.

## Stationary observations

[Recordings](../sphero/results/prism-ir/) and [offline replay](results.json).
BOLT accepted all six channel 3 sends. All 11 physical reads were
empty. Optical emission, incoming light from a peer and the spatial
mapping on hardware still need an independent IR partner.

The software link delivered channel 3 on 23 of 24 ticks to each brain.
Deleting only incoming messages on recorded packets changed 2 BOLT
and 3 SPRK+ rounded intents. Peak heading differences were under
0.13 degrees. Substituting 7 changed both final bend fields and zero
rounded commands. The four recorded brain histories reproduced through
fresh midpoint restarts with the remaining packets. No learned code
or coordination demonstrated. The first listen capture had a late
empty velocity callback during teardown. The adapter now ignores empty
callbacks and removes its listener before disabling the stream.

~~~powershell
python -m pandora verify frankenbolt-prism-ir
python -m unittest sphero.test_prism_ir sphero.test_whole
~~~

[Prediction](../log/2026-12-16/1953-prism-ir.md) and [lead](../debt/pool/2026-12-16-prism-relay-presence-changes-stationary-intent.md).
