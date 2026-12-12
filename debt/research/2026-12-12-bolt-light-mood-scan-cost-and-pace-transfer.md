# BOLT light mood scan cost and pace transfer

Kind: research
Opened: 2026-12-12 20:31 by codex
Area: bolt

## Owed
The new mood can search twice on familiar routes (163 scans vs 89 per steady return). On changed pace its first model missed by 35 cm vs 29 cm. Relative search alone also relied on motion in darkness before a simulated sensor floor was added. See the 20:28 lighting log.


## Done when
Compare a learned search budget with the current scheduler on fresh steady, changing pace, dusk and dark traces. Report actual processing time, scan counts, errors and distant matches, including half and full strip density. Recheck the sensor floor once hardware traces exist. Coordinate with the physical floor trials item before hardware work.


## Thread
### 2026-12-12 20:31 · codex · open

### 2026-12-12 20:32 · codex · open
Follow-up to the 20:28 log. Independent of the choice-dial energy line. Unclaimed.

### 2026-12-12 20:37 · codex · claim
Replacing the mood scheduler and perception gates in codex/learn-light-mood. Simulated density, cost and timing comparisons here. No hardware work.

### 2026-12-12 20:51 · codex · close
Simulated comparison complete in the 20:44 log. Three starts passed, with timing, half/full density and forced decisions checked. No runtime lux floor remains in the learned policy. Real floor validation remains under the existing physical trials item.
