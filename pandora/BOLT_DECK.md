# Yin console

Open /bolt#t1 on the Pandora server started with --t1-control. The control-free server retains the simulator and log viewer. The overview starts Spark. A saved deck selection still takes precedence on the deck. Restart an older server to load Spark. A brain selection in the deck applies to the next Start Yin on that page. It does not arm a motor on its own. Stop works across viewers. Leaving the controlling page requests a stop and the existing lease expires if heartbeats fail.

| Glyph label | Brain | Memory |
|---|---|---|
| Spark | Yin’s faster directional habituation, inherited from Fatigue | frankenbolt-console/spark |
| Rings | Original volumetric exploration with two memory rings | frankenbolt-roam |
| Fatigue | Local effort mismatch and deformable seams | frankenbolt-console/effort |
| Soft cloud | Delayed restoring feedback, gain 1.6 | frankenbolt-console/soft |
| Storm | Strong feedback, gain 2.4 | frankenbolt-console/strong |
| Twins | Mirrored strong clouds with independent histories | frankenbolt-console/pair |
| [Aster](../frankenbolt-aster/README.md) | Experimental Storm descendant with oriented prediction error and two recovery times. Checked in the twin and on recorded samples only. | frankenbolt-console/aster |

The additional branches start fresh on first use. Later starts restore each branch's last saved tissue and rings. Reconnect clears clock, light baseline and packets in flight. Twins accepts planar motion, applied roll, light and memory. Other inputs are unavailable on that card. Only the single brains have stationary display outputs. No direct wheels or IR transmission. The browser never supplies motor values. The cloud brains are experimental and sensitive to sampling rate.

The line integrates raw planar velocity from the beginning of each connection. The grid auto-scales, distance is cumulative, and old points are thinned on long runs. Odometry drifts. The line and grid never enter the brain. Meters show incoming signals before cuts, with ring storage shown as peak absolute amplitude. A dash means no recent reading. A slash through a label means that channel is disconnected or unsupported. Cuts apply across brains for the current server session.

The scrubber replays the saved Yin Fatigue run 4. Changes to live switches do not alter recorded samples. Start Yin always addresses hardware. To test without a device use python -m unittest pandora.test_deck pandora.test_remote. The suite uses a fake transport and real volume workers.
