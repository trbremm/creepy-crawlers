# Happy accidents

Small surprises from BrownianMotion. Each entry points to the run that could prove it wrong.

## 01 · A fading memory, a growing turn

[17 December 2026 · first twelve siblings](log/2026-12-17/2156-brownian-motion.md)

The motion signal stopped. Six tenths of a second later, sibling 1704 was
still turning further away from the direction its memory-off twin requested.
Their separation grew from 18.15° to 19.63° while familiarity faded.
Ten of twelve random brains peaked late. The stock brain peaked immediately.
These are motor requests from live simulated brains given identical inputs.
Try `python -m pandora.brownian_read brownian-panel` and look for 1704.

## 02 · Same count, different siblings

[17 December 2026 · 120 fresh siblings](log/2026-12-17/2204-brownian-large.md)

First a push east, then one north. Each time 94 brains reached their
largest difference from a memory-off twin after the push ended.
Look closer and two traded places. 1814 peaked late only on the first
push, 1909 only on the second, by a hair (0.004° extra).

For a bigger surprise, watch 1851 at ticks 162–163. Its requested direction
swung 42° in a tenth of a second while the twin held steady. Sibling 1836
barely reacted to either push. Try `python -m pandora.brownian_peaks brownian-large`.
All pushes were simulated velocity signals. Would swapping their order
change which siblings trade places?

## 03 · Losing one cell hurt more than losing 24

[17 December 2026 · HighLife ring](log/2026-12-17/2300-brownian-ring.md)

Erase the last word of a three-word ring and it comes back with its
neighbours swapped. Leave 23 of its 24 cells in place and the whole
board no longer spells any aligned message at ticks 96 or 192.
Every choice of the missing cell did this in the one ring tested.
Try `python brownian-ring/check.py` for the first broken message.
