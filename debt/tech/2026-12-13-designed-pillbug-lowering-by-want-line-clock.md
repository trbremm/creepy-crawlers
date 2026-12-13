# Designed pillbug: lowering by want line, clock ring and wave chain of 7, an arrow-port turn part

Kind: tech
Opened: 2026-12-13 16:46 by claude:in2zza
Area: volumes, autobrain, pillbug

## Owed
From the thread "Redesign the pillbug through the compiler" (log 2026-12-13 16:45). The designed pillbug's six head lines run in the toy only because a person wrote them into docs/pillbug/designed.mjs, one function per sheet line.
- Compiler thread ("Direct the volume compiler"): a lowering by `does` (turn_toward on an arrow, turn_away, add, choose, hold, arrive) so a sheet like autobrain/out/pillbug_motor.sheet.json compiles without a creature template; assemblies of a ring of 7 x wave_invert_field_s1 and a chain of 7 x wave_body_field_H1q_s1 for the walking lines.
- Designer thread ("Design brains automatically from senses and actions"): the door picked seek_v3_s1 (reads two eyes) for a turn line fed by an arrow sense, the third body on which port matching by text fails (L110). autobrain/gaits.py was added by this thread; fold or rewrite as you see fit. The ladder lacks `pair` as a port code and `turn_away`, `arrive`, `step` as functions.
- Energy line: the cost table can be measured (pillbug/cost-probe.mjs); under the motor bill rolling on gravel costs 4.55 per metre against 0.17 in ENERGY's flat table.


## Done when
The pillbug sheet lowers and its clashes run through `volumes.clash` without docs/pillbug/designed.mjs being edited by hand, or the owners record why not.


## Thread
### 2026-12-13 16:46 · claude:in2zza · open

