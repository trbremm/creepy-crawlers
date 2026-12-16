# From ear to voice

[Watch both tissue blocks](ear-to-voice.mp4). Each row shows seven
slices of one living volume. Read left to right from the outlined
incoming contact to the five signed loads and the emitted channel.
Rust and teal show opposite displacements, with nonlinear contrast.
Each history line shows the outgoing channel. Blank means silence.

## Change one message

Run from the root. The first command changes only what Yang hears
at 0.4 seconds in [world 1701](1701.json). Try the same channel, turn
it off, or try Spark. Each command prints up to 20 subsequent ticks.

~~~powershell
python -m pandora.voice_play
python -m pandora.voice_play --brain yang --tick 4 --channel 2
python -m pandora.voice_play --brain spark --tick 3 --channel silent
~~~

At 0.4 s, substituting 3 for 2 does nothing yet to Yang's voice.
At 0.6 s the largest change in signed load reaches .005488. At 0.7 s
the original byte is 96 and the altered byte is 95. That crosses the
boundary between channel 3 and 2. At 0.8 s both emit 4. In Spark,
substituting 3 for 2 at 0.3 s changes channel 1 to 2 at 1.2 s.
These cases were selected by scanning up to 39 early ticks for the
first substitution per brain with a changed symbol within 20 ticks.
The later sensory inputs, own send copies and LED feedback stay
recorded. This isolates an influence on expression. A freely responding
partner could have changed the subsequent conversation.

## What was supplied

[The genome](genomes.json) grows the same extra organ in each of
[Mendel's two founders](../mendel/voice.py). Ears mean incoming codes
on the existing software relay. Voice means the emitted channel or
silence. No microphone, sound synthesis, physical IR or hardware
changes are involved. A signal takes one tick to reach the other
animal's ear. Channel zero excites a real site. Silence adds no pulse.

* Eight positions around the first face carry the eight codes. The
  supplied circular order makes some channels neighbours. Neither
  contact meanings nor desired replies are supplied.
* A copy of the animal's last transmitted code pushes with the opposite
  sign and 45 percent amplitude. This lets coincident signals interfere.
  The original applied feedback port also remains on the body.
* The [tissue](../volumes/voice.mjs) has 175 sites and 430 local edges.
  Three simultaneous spring updates run per 100 ms observation. Each
  edge exchanges equal and opposite force proportional to extension.
  A fading average of squared extension reduces local stiffness as
  1 / (1 + 6 times the average). This adapts the strain principle from
  [plastic seams](../volumes/PLASTIC.md). It is supplied habituation.
* Five opposing pairs on the far face push and pull ten existing
  expression bonds before the parent updates. The first pair loads
  the byte readout. Four load the enables. The ordinary volume still
  determines the byte, enables, lights and motor intent. No direct
  scalar message lands in parallel. LED values return separately
  through [the paired model](../frankenbolt-partner-link/README.md).

## What survived the controls

The [isolated probe](probe.json) separates all eight impulse traces.
Their first nonzero loads arrive two ticks later. Opposite sites reverse
the strain. A second sign reversal restores it. After driving one site
32 times, clear every displacement and velocity. With further writing
disabled, the same pulse peaks at .000446 after same-site history,
.06036 after opposite-site history and .06034 in fresh material.
Removing the stored edge loads restores the fresh response exactly.
This is a local memory of strain. No training label identifies a good
response.

[Pandora](../pandora/voice.py) ran six 18-second live pairs in the
[busy arena](../frankenbolt-prism-arena/README.md), phases 1701-1706.
Replay on each pair's own packets counts outgoing symbol changes
over 1,080 decisions per brain. Both silence and the eight codes count.
A sequence difference can reflect many earlier messages.

| Intervention | Spark | Yang |
|---|---:|---:|
| Replace incoming codes by 3 in original parents | 0 | 0 |
| Same substitution in parents rescaled from 255 to 7 | 10 | 245 |
| Same substitution through new organ | 46 | 393 |
| Mute the new organ's peer input | 97 | 399 |
| Disable local plasticity from birth | 49 | 320 |
| Remove the new opposing copy | 22 | 394 |
| Remove own LED feedback | 51 | 349 |

In every world, cutting the middle 25 edges made the original and
constant-code outputs identical at every tick. Cutting versus leaving
the organ connected is a different comparison. That changed 65 and
286 symbols. The [range control](scale.json) is a follow-up, using
the same input history. The effect of scaling cautions against
attributing all changes to geometry. Sensitivity does not establish
selective listening, understanding, cooperation or better behaviour.
One density and one layout were used. A useful next test would swap
channel locations and match the energy reaching the voice.

## Reproduce

~~~powershell
python -m pandora verify frankenbolt-voice
python -m unittest pandora.test_voice
python -m pandora.voice_probe
python -m frankenbolt-voice.scale
python frankenbolt-voice/watch.py
~~~

The last command renders the recording with Pillow, imageio-ffmpeg
and Windows fonts. [Per-world results](trials.json) include final
state and trajectory hashes. Each live trial also serializes and
rebuilds the two brains midway with the original world and pending
transport, requiring the same trace and final state. The offline
worker blocks network calls. The complete numerical replay passed.
This experiment has its own route and leaves the physical pair and
their private memories alone.

[Prediction](../log/2026-12-16/2042-ear-voice.md) and
[verification lead](../debt/pool/2026-12-16-a-spatial-ear-changes-the-outgoing-symbol-on.md).
