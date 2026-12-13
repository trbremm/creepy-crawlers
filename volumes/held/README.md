# Boards held back by the shelf door

Wiring files that compile and replay exactly but whose parts the board gate refuses
(`python -m volumes.door --boards --strict`, owner decision D1, 2026-12-12). They stay here, tested
in `volumes/test_strip.py`, until their parts pass the door; then they move to `volumes/boards/`.

| Board | Held because |
|---|---|
| libbug_cord.json | frelay_L1H3_s1/s3 are not marked ready (pool lead on the field relay in the critters bug) |
| libbug_clock.json | wave_invert_s2 has summed links |
| twowant_cord.json | wrelay_avg_s2 is not marked ready (pool lead on the wave relay, 2026-12-13) |
| stretch.json | compare_g4_avg_s2 is not marked ready (the stretcher's relay line, relay_avg_s2, is) |
| fish_twowant2.json | lowered from volumes/ladder/twowant2.plan.json: the cord is one share_channel pass (nodes pass_cord_<stage>__…); same machine as fish_twowant.json (bends equal tick for tick); same parts, same gaps (fish_twowant2.gaps.json) |
| fish_twowant.json | lowered from volumes/ladder/twowant.plan.json (volumes/lower.py); wrelay_avg_s2 not ready, wave_invert_s3 summed; head lines are gaps (fish_twowant.gaps.json) |
