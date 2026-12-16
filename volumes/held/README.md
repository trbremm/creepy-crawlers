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
| fish_twowant2.json | the whole designed fish, lowered from volumes/ladder/twowant2.plan.json with 0 gaps (head since 12-13 19:43: bearing_s2 and steer_s2 through the ribbon kernel, vigour threshold); = water/twowant.py TwoWantFish to 2e-15. Held: bearing_s2, steer_s2 and wave_invert_s3 have summed links, wrelay_avg_s2 is not marked ready |
