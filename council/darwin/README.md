# Darwin's first school

Restore one end of a simulated fork without changing the other. Start from the repository root with Python and Node 22.17.

~~~powershell
python -m pandora.darwin_demo
python -m pandora.darwin_demo --target C --control reverse
python -m pandora.darwin_demo --seed 29 --control skip
python -m unittest pandora.test_darwin_school pandora.test_mendel_spare pandora.test_routes
python -m pandora verify council/darwin
python -m pandora grow "Do it. Tell the Darwin thread to grow local Darwin through Pandora with his own genome, volumetric brain and school." --body Lab --test darwin_school --out darwin-fresh
~~~

Use a fresh output directory for each growth. The demo reads a frozen pupil and runs new pulses. Select seed 11, 29 or 47 and live, skip, reverse, deaf or erase. Bits are printed in switch order, starting at 1. Dots mean silence. A and C mean conduction. Only the evaluator sees the mounting and parental bits.

Try seed 11 with target A. With 011, testing switch 2 wakes C. Darwin proposes 3 to wake A. Mirror both samples and he sees A during the test and proposes 2. Change only the first bit to 1 and both ends wake together. He stops. Now inspect 001 on a mirror. A already works and he changes C anyway.

## Who supplies what

Pandora Lab owns the [school](../../pandora/darwin_school.py). Mendel validates a bounded [Darwin card](../../mendel/darwin.py) per seed and develops the Spark lattice. Each numeric JSON contains that genome, board digest, frozen contacts, RNG, birth examples, exam traces and scores. The live [Cajal stopping organ](../../volumes/cajal_stop.mjs) propagates input and motor pulses through a 5 by 5 by 7 spring mesh. Its 104 coincidence fields cover the allowed readings. It starts with a supplied preference for probes. Exploration during lessons and local reward updates use the organ's own RNG and contacts. There is no Cajal adviser or trained Mendel pupil in the loop.

Two parents contribute three switches through Mendel's seam. The first switch disconnects B and recruits a shared feed. The other two normally disconnect C and A respectively, exchanged by the mounting. With sharing, either working end supplies both. The [mutable spare](../../mendel/darwin.mjs) gets one flip and its inverse. Each proposal grows a separate child. Cajal electrodes measure a pulse above 0.5. The host supplies the endpoint code A + 2C and the target. An observation returns to the chosen socket with a unit offset. The organ can stop, propose immediately or buy one reading for 0.12 before deciding. Correct earns one. Stop is correct if already satisfied or no single flip works. The judge checks all alternatives separately. Its counterfactuals never enter the sensory ports. Python checks the measured outcomes against parental bits.

The lab runs a Node process restricted to four module files, with network connections and fetch trapped. No hive, model responses or planning callbacks are loaded. Growth restarts after 3,200 of 6,400 lessons per pupil. Verify repeats training uninterrupted and compares all recorded artifacts, including training trace digests. Frozen tests check contact immutability. The unit test separately reloads each checkpoint. The school is episodic, with a held field during one test and learned contacts across cases.

## How to read the evidence

[Results and limitations](../../log/2026-12-17/2026-darwin-traits.md). Each trace row records starting code, first action, spare reading, restored reading, final edit, child reading and success. First actions 0 to 2 request switches 1 to 3, 3 stops and 4 to 6 propose switches 1 to 3. Final edit 0 stops. Other final edit numbers are one-based. No filtering of legal proposals. Reconstruct the panels with `panel(seed+40000, 8, True)` and `panel(seed+50000, 8, True, True)` from the school. Eight repeats cover all 16 combinations of recipe, mounting and target per panel. Counts are repeated trials across three independent births.

The fixed reference always buys switch 2 and uses the changed endpoint to infer the mounting. It has a supplied independence rule. Compare its accuracy and cost separately. This lead concerns supplied conduction traits on simulated tissue. There is no autonomous trait discovery, developmental time series, locomotion test or open-ended genome designer.
