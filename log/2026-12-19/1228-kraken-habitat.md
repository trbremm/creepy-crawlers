# Moving the nested Kraken into a live tidal garden

Prediction before integration. Lookup L231 and the [childhood forks](1153-kraken-childhood.md) suggest separating the background scent from its spatial differences. The [feeding experiments](../2026-12-18/2247-kraken-forage.md) separate an arm contact from ingestion. Pandora's depth-two seam replay does not run this body. Reuse the validated childhood genome, Sea, the concentration grid and the earlier solo school, and the published tentacle physics. Expect identical motor commands on unedited twin branches and divergence after an environmental change. Keep the eight-object research tank as a regression. The new habitat should let someone move physical objects and follow the consequences into the senses and back out to the water. No automatic steering.

## One continuous pool

[Play the site version](../../docs/kraken/garden.html), download the [portable HTML](../../kraken/results/garden-v1/Tidal-Garden.html) and open it in a current browser, or [watch the short tour](../../kraken/results/garden-v1/garden.mp4). The site registry, journal, old tank and research comparison now point to the garden. There is no deployment step in this work.

The original eight-arm MuJoCo body pushes against water through arm drag. The browser uses a Mendel-developed set of nodes and the pressure, prediction, rhythm, olfactory, growth and motor circuits used in the childhood study. The default tissue combines eight independently practiced arms with central memory from a sensory tape. Start with a naive or growth-disabled sibling in the lab. No drawing or observer code chooses an action.

There are 28 moving physical objects. Six are food, sixteen are tethered plant points, and six are weighted bodies. Four chains of three points carry strain between contacts. Two other tips can become coupled. Five seven-second tides change currents, vision, spring resistance and coupling without resetting the swimmer. A shaded patch attenuates light and current according to mantle location. The decorative stones around that patch have no collision geometry. The soft boundary acts on the mantle and objects. Arms may cross the bank and each other. Water transport is a coarse shared current and a local drag approximation, not a full fluid solver. The tide and shelter rules are supplied. Food regenerates after 145 or 850 ticks. A mouth encounter within .28 m feeds the swimmer. Food and scent tools are explicit external interventions.

## Try it

1. Choose Whole pool, then Fork. Pause and advance one sample. The gap should be zero until you change something.
2. Select Scent and tap inside the bank. Follow the plume, the input bars, the head and ring, the arm trees and the bend and grip commands. Select an arm column to highlight it. The scent tool deposits a source for 100 samples while release is enabled. Previously released scent remains in the water.
3. Return to the saved moment, fork again and change the head to Differences only. The outlined twin continues with its original settings. The largest distance between corresponding tips is a ruler. It does not measure intention or preference.
4. Save up to five moments in the current tab. Download a moment to keep it. Reopening restores the primary body, brain, settings, current and dye field and pauses the tank. The comparison twin and a held pointer are deliberately released. The Cajal readout here is a passive event log for contact, meals and changes in cell count. The broader offline fork screen remains in the childhood study.

## Checks and rebuilding

Run from the root with Node 22, Python 3.13, Playwright and installed Chrome. For the optional clip use imageio-ffmpeg. Use the existing birth file or run the first command on the output of the earlier Pandora childhood study.

    node kraken/build_lagoon.mjs CHILDHOOD_DIRECTORY
    node kraken/lagoon_test.mjs
    python -m pandora ship build
    python docs/tools/site.py check
    python kraken/garden_smoke.py
    python kraken/pack_garden.py kraken/results/garden-v1/Tidal-Garden.html
    python kraken/garden_smoke.py --file kraken/results/garden-v1/Tidal-Garden.html
    python kraken/film_garden.py kraken/results/garden-v1

One deterministic fixture started without overlaps, stepped for 63 samples and reproduced the next 28 samples through exact final state equality after a fork. Turning off current and light together changed commands. On a separate paired start a scent deposit alone changed commands within eight samples. Direct placement at the mouth replenished energy and the eaten object returned. All five phase selections ran for 80 samples apiece. The original 25-second contrast fork still ended at mean tip radius .9468731874. The parent garden and plume modules are now shared through browser imports. No new claim of food seeking or self-sufficiency.

On Windows the default Python server served mjs as plain text. The test server sets the module MIME type explicitly. The initial phone-sized standalone test also found a floating canvas obscuring the download button. Moved the pane to the upper edge. Retested the site and self-contained file in Chromium at 390 by 844 and 1280 by 950, including manual steps, fork, feeding, undo, moving a shell, pulling, scent, night, light, cut, rebirth and a save round trip. Physical phone browsers were not tested. Static checks covered all 406 registered pages.
