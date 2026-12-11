## 2026-12-11 11:00 — Integration pass for recent volume and creature work

Reviewed 9 to 11 December commits after fetching origin. Merged the directional router (9d7ffa03) with the entropy-audit commits (13f5bcd1 was the current main), keeping both sets of journal entries. Linked the router from the home and comparison pages, the flight page to the creature audit, and the wrap completion result to deformable capsule contact.

Rechecked frozen routing weights in Python (PyTorch 2.6.0, CPU, one thread). Imported `Router`, `COPIES` and `score` from `ribbon/tree/router_school.py`. Loaded `hyp:1` through `hyp:3` from `router_mixed_reach_20261211.json`, with radius 0.8. For each model and emitter count in `COPIES`, scored depth 7, curved geometry, reach 0.5, new placement 4721 and phase labels off. The 25-degree cone passed 1,536/1,536 fresh routes and 6,144/6,144 changes. The radial control passed 0 in both. [Raw check](../../ribbon/tree/results/router_integration_20261211.json).

Headless Edge stepped all 216 model/start/target combinations at each of 1100 and 390 pixels. Restart, address changes and end-of-trace controls passed. `python volumes/check_engine.py` passed seven tests, `node fly/field_check.js` matched Python within 2.14e-5, and rerunning `node energy/creature_prune.js energy/results/creature_prune_20261211` reproduced the published JSON data.

Queued four integrations in [ROADMAP.md](../../ROADMAP.md). Held completion needs a regrasp signal before transfer to deformable feeding. Descriptor cuts need task-specific tests. The directional socket still uses a paired marker and a hand-written angle rule, so shelf use needs an unpaired field-port test. The Sphero twin provides a separate rolling fixture for motion shortfall before any reverse policy is added.
