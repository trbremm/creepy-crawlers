# Two Prisms on a moving floor

[Watch world 1603](world-1603.mp4). At 9.9 s the SPRK+ twin receives
channel 2. On the same packets with all incoming codes replaced by 3
since birth, its rounded heading is 67 degrees. With live messages
it is 68. This world was picked after the run. It accounts for 21 of
the 37 command differences.

## What moved

Six starting phases, two independently grown copies of the [Prism
genome](genome.json), 18 seconds per trial. [Pandora](../pandora/prism_arena.py)
runs the existing offline volume and ring memory. [The simulator](../pandora/prism_arena.mjs)
uses the rolling twin's free velocity update every 5 ms, equal mass
contacts and two prescribed moving bumpers. The 62 by 42 cm box has
two fixed posts, alternating rough patches, changing currents, gusts
and two moving flashing lights. BOLT senses local light. SPRK+ has
no light input. Motor time constants of .21 and .18 seconds are
assumptions. Neither brain sees the other's position or the world
schedule. External forces contribute to distance travelled.

Each volume selects a byte and four enable bits. With any bit active
the previous tick's high three bits reach the other brain on the
existing software relay. Own emission feedback is separate. This
models an ideal link with 100 ms delay, no range, occlusion or
direction. No physical IR claim. There was no hardware access.

## What changed

| Live pair condition | Mean distinct 4 cm squares | Mean combined travel | Mean powered stall per ball |
|---|---:|---:|---:|
| Busy, live messages | 22 | 1.562 m | .733 s |
| Busy, receiver muted | 21.5 | 1.523 m | .658 s |
| Busy, received code fixed to 3 | 22 | 1.563 m | .742 s |
| Quiet, live messages | 15.67 | .533 m | 3.383 s |

The quiet control removes lights in motion, obstacles, gusts, currents
and rough patches together. Both quiet and busy conditions used all
eight channels. Busy live pairs contacted bumpers during 66 tick
intervals and walls during 166. They never touched the posts or each
other. A contact spanning several intervals counts several times.
Coverage counts the union at decision instants. A powered stall means
less than 1 mm net displacement over a 100 ms powered interval.

On a separate replay holding sensations and own emission feedback fixed,
muting the partner changed 1,397 of 2,160 rounded speed and heading
pairs. Keeping message timing but replacing codes with 3 changed 37
across five of six worlds. Both counts compare whole histories. The
live and constant arms covered exactly the same number of squares in
each world. Evidence of influence leaves useful coordination open.

## Reproduce

~~~powershell
python -m pandora verify frankenbolt-prism-arena
node --test pandora/test_prism_arena.mjs
python -m frankenbolt-prism-arena.history
python frankenbolt-prism-arena/watch.py 1603
~~~

The last command plots an existing recording with Pillow, imageio-ffmpeg
and Windows fonts. Choose 1601 through 1606. For a fresh run change seed
in `python -c "from pandora.prism_arena import panel; print([r['stats'] for r in panel(1620)])"`.
The four arms and a midpoint brain restore run without the hive.
Both brains are serialized and rebuilt while the world retains the
pending sends and physics. The built-in check compares the rest of
the trajectory and final state. A separate complete rerun reproduced
the [traces](1603.json), [trial summaries](trials.json) and [means](results.json).

[Prediction](../log/2026-12-16/2000-prism-arena.md) and
[verification lead](../debt/pool/2026-12-16-variable-channels-change-37-matched-commands.md).

## Which moment mattered?

In the [follow-up](history.json), all 37 changed commands came from
the SPRK+ side (index 1). Replay both histories up to each selected
tick. With the original history, changing only the current code to 3
(currentOnly) preserved all 37 original commands. With the constant
history, restoring the real code just for this tick (historyOnly)
preserved 36 of the 37 constant commands. At 9.9 s in 1603 the two
histories still gave 68 and 67 degrees when both saw channel 2.

This comparison selects disagreements after seeing the results.
It shows a history effect without locating it in a particular memory
mechanism. The two sides differ in light sensing, rolling response,
placement and experiences. Swap them before attributing the asymmetry
to hardware. Both received the same genome.
