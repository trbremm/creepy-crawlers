# Spark and Yang exchange messages and drive their lights

[Watch world 1603](world-1603.mp4). The swatches show each brain's
last applied lights at eight times device brightness. Out and In show
the software relay. Blank means silence. The moving lights in the arena
are environmental stimuli. The balls do not have a simulated view of
each other's LEDs.

## On the pair

The [paired runner](../pandora/paired_roll.py) uses the existing
Spark branch for Yin on BOLT and the speed-sensitive Yang branch on
SPRK+. A server already running old Python modules needs a restart
before using the updated /pair controls. The separate single-brain
deck and observation tools retain their own paths.

Both brains already have RGB and message ports. The [link](../sphero/partner_link.py)
takes the top three bits of each IR byte. Any active enable bit sends
that channel to the partner. No channel has an assigned meaning.
The receiver gets the latest eligible send once. The normal delay is
one frame. With drifting device clocks an ahead-of-frame message can
cross after 100 ms. Samples expire at 350 ms. The transport is local
software because SPRK+ lacks native IR. Own transmission feedback stays
separate. With one body selected only its lights are connected.

Every fourth frame a changed LED request can be sent if no earlier
one is outstanding. Spark's front and back RGB go to the corresponding
BOLT lamps. Yang's front RGB goes to the main LED and its rear blue
component drives the aiming lamp. Rear red and green are absent and
represented by zeros. Values range from 0 to 32. The six feedback
values record acknowledged commands. They do not measure light.
Each light worker clears its outputs on exit. The existing BOLT matrix
pixel remains separate. Live speed limits and motor gates are unchanged.

[Stationary bench](../sphero/results/partner-leds.jsonl). Copies of
the existing memories received velocity with constant darkness and
zero applied roll. No motor commands or checkpoint writes. Both
received 19 messages over 20 samples. Four distinct accepted RGB
vectors returned to Spark and five to Yang. Cleanup completed.
Clock drift and individual cleanup were subsequently tested offline.
No physical rolling trial with this link was performed.

## In the moving arena

Six fresh pairs from [Mendel](../mendel/partners.py), same 180 ticks
per seed and floor as the [Prism study](../frankenbolt-prism-arena/README.md).
The simulation reuses that floor by exporting its physics and light
functions. The original source receipt was refreshed and its entire
study replayed unchanged. Here LED application takes one tick with no
Bluetooth failures. Each pair's midpoint brain restore reproduced
its trajectory and final state. The simulator retains the original
20-unit cap for comparison. These runs do not calibrate physical speed.

| Intervention on fixed packets | Spark commands changed | Yang commands changed |
|---|---:|---:|
| Remove received messages | 362 | 651 |
| Replace received channels with 3 | 1 | 28 |
| Remove own LED feedback | 481 | 885 |
| Replace available LED components with 16 | 49 | 534 |

Each column covers 1,080 rounded speed and heading pairs. The
[neutral color follow-up](colors.json) checks the unmodified command
sequence before substituting values. All tests replay whole histories.
A difference can accumulate over many steps. This experiment does
not isolate one flash, demonstrate a common language or establish
a benefit to exploration.

## Reproduce from the root

~~~powershell
python -m pandora verify frankenbolt-partner-link
python -m frankenbolt-partner-link.color_probe
python -m unittest pandora.test_partner_link pandora.test_partners
python frankenbolt-prism-arena/watch.py 1603 --partners
~~~

The last command needs Pillow, imageio-ffmpeg and Windows fonts.
For a motor-free bench run with both awake and disconnected from
other apps, use a fresh filename with
`.venv/Scripts/python -m pandora.partner_bench new-colors.jsonl`.

[Prediction](../log/2026-12-16/2021-spark-yang-link.md) - [Request](request.json) - [Detailed results](trials.json) - [Independent check pending](../debt/pool/2026-12-16-removing-own-led-feedback-changes-spark-and.md)
