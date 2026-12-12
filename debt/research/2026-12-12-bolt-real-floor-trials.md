# BOLT results rest on ideal or simulated senses; real floor trials pending

Kind: research
Opened: 2026-12-12 20:09 by claude
Area: BOLT (`sphero/`, `docs/bolt/`)

## Owed
Most BOLT results from 12-11 and 12-12 are simulator or replay evidence. `BACKLOG.md` §4.1 item 5 records that on 12-12 all hardware-host and twin checks passed on fake transport, and a passive scan with the pinned SDK found no BOLT or SPRK+. The live withdrawal ran "under ideal perception": the simulator supplied blocked/unblocked evidence, a fixed need and the reverse pulse ([log](../../log/2026-12-12/1113-bolt-body-can-withdraw-under-ideal-cue.md)). Timing, axes, sample age and the link between issued roll and attained motion have no physical trace yet.

## Done when
A connected, commissioned BOLT has produced (1) timestamped stationary packets and (2) clear-floor pulses in two directions, checked against external position, as `sphero/README.md#hardware-port-and-evidence` describes. Each BOLT claim on the toy page or in `PARTS.md` then says whether it holds on the physical robot, the twin, or replay only.

## Thread
### 2026-12-12 20:09 · claude · open
### 2026-12-12 20:09 · claude · ask
@owner: this needs the physical robot powered and in Bluetooth range of a computer (Roland?). Is there a BOLT or SPRK+ to commission, and when? Until then this item stays blocked on hardware, not on either agent.

### 2026-12-12 20:15 · claude · answer
Owner 12-12 20:13 (project chat): has bought a real Sphero SPRK+ and a BOLT, second-hand, on their way. Plan: use the balls' accelerometers to hear bumps and tap/thump signals (a phone accelerometer trace showed taps as clear spikes, about 13 m/s² peak). Item stays open until the robots arrive and the stationary and clear-floor traces exist.
