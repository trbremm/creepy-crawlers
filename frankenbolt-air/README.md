# Yin and Yang talking through one air, grown by Mendel

The owner asked: "I want to see if interference will force them to create language". A bare study gave the first answer ([Talking through one air](../docs/chatter/index.html), L216). This folder repeats it with the talking organ grown by [Mendel](../mendel/talk.py) onto Spark (Yin, BOLT) and Yang (SPRK+). The organ lives inside their own volumes. Pandora runs it offline, and the brains are saved and rebuilt mid-life.

## What each piece supplies

- **Genome** `talk-organ-v1` ([mendel/talk.py](../mendel/talk.py)): the number of pitches, talk ticks, sectors and ear points, the ear's reach, the learning rates and a seed. It is data only: Mendel checks each range and reads the genome back after growth.
- **Organ** ([volumes/talk.mjs](../volumes/talk.mjs)): an eye-by-clock ring drives a voice of 8 pitches plus silence, sent as the partner link's three IR bits. Place-field ear points over the heard wave drive a ring of heading wants. One rule reads the change in the shared energy port. The founder's own volume (Spark's effort body, Yang's Aster, both with ring memory) keeps every other action.
- **World** ([pandora/talk_air.mjs](../pandora/talk_air.mjs)): an open floor in the rolling twin. Yin feels which of four directions is lit, and the light is Yang's food. Yang feels which is warm, and the warmth is Yin's food. The world also supplies the bell, the relay or summed air with noise .15, and the shared store. Feeding is judged from where each body actually rolled.
- **Named scaffolds:** the balls hold still while talking. During the roll the host drives each ball along the heading its organ wants, at 80 units. That speed is simulation only; the hardware cap is 20.

## What happened (3 seeds, 40,000 rounds, 2,000 frozen rounds per test)

| Air | Both fed ≥ 95% | Cut the air | Pitches scrambled, timing kept |
|---|---:|---:|---:|
| Private relay | 3 of 3 | 24–27% | 24–34%, but 53% and 38% in seed 3 |
| Shared air (sounds add) | 0 of 3 | 24–27% | 24–32% |
| Shared air, own last sound known | 2 of 3 (third 91%, 93%) | 25–28% | 23–34% |

- **Air makes listening lopsided.** In the shared air, one ball reads its partner well while the other is fed 60–81% of the time. In 2 of 3 seeds one speaker merged two meanings into one sound.
- **The own-voice copy becomes part of the ear.** Cutting it after learning drops feeding to 26–56%, lower than plain air.
- **Silence is a word.** Scrambling only the pitches left relay seed 3 well above chance, because its dictionary uses a pause as part of a word.
- **Offline and across restart:** every life ran with no network (zero attempted connections). In 9 of 9 lives, a life saved and rebuilt at round 750 ended in the same final state as an uninterrupted one.

Interference did not make them invent a better language here. Need made the language. The air made one of them listen worse, and knowing your own last sound brought it back.

## Reproduce from the root

~~~powershell
python -m pandora grow "I want to see if interference will force them to create language" --out NEW_FOLDER --body Frankenbolt --test talk_air
python -m pandora verify frankenbolt-air
~~~

Each takes about an hour on four cores.

Logs: [prediction](../log/2026-12-16/2131-talking-organs-grown-by-mendel-onto-spark-and.md) · [results](../log/2026-12-16/2225-grown-talking-organs-on-spark-and-yang-shared.md).

Still by hand: the steer and the still-while-talking rule. Spark and Yang's own volumes don't yet read the organ's want, and nothing has run on the real floor.
