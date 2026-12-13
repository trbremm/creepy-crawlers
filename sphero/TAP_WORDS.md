# Two sayings through the BOLT ear

Experimental, advisory only. These three-knock words use the [project's proposed alphabet](https://github.com/trbremm/creepy-crawlers/blob/ab2db6f26c84680f146004f1ca3f8be83a70d838/sphero/TAP_LANGUAGE.md). The word assignments are provisional. Keep the existing quick and spaced two-knock language in a separate listening mode. Nothing here issues motor commands.

| Word | First pause | Second pause |
|---|---:|---:|
| here | 0.25 s | 0.25 s |
| stop | 1.20 s | 1.20 s |
| again | 0.60 s | 0.60 s |
| me | 0.25 s | 1.20 s |

Say the same word twice in separate stationary BOLT listen recordings. Start each recording with a second of quiet for calibration. Allow the last knock to settle before ending the recording. The experiment used 4.2 seconds per frame. The recordings must be BOLT JSONL sample events with host_t in seconds and raw.accelerometer containing x, y and z. A single continuous recording needs a framing mechanism that this experiment does not supply.

~~~powershell
node sphero/tapwords.cjs --example
node sphero/tapwords.cjs first.jsonl second.jsonl
~~~

The example reconstructs a selected synthetic rescue, including the JSONL reader. The normal command uses the frozen hard ear (seed 11). Each reading needs exactly three detected onsets and both gaps within 150 ms of the intended letter. If at least one complete reading exists and complete readings agree, report the word. Otherwise report repeat. The two-saying answer is issued after both recordings. Identical errors can survive. Never treat this experiment as a reliable stop command.

[Browser and Node receiver](../docs/bolt/tapwords.js) · [Study and limitations](../log/2026-12-13/1447-pulse-positions-and-bolt-taps.md)
