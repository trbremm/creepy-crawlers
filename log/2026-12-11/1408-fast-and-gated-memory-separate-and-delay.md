## 2026-12-11 14:08 — Fast and gated memory separate and delay lengths trade query ages

Ran the frozen board with 32 opposite-sign cue pairs at each of 1× and 2×
upstream density. Cue amplitudes ranged from .65 to .95. The same 32
pairs were reused across parts and densities. No weights changed.

```sh
python ribbon/memory_tiers.py docs/volume/results/memory_tiers_20261211_board.json
```

The fast bit picked A before B and B after the switch, 64/64 at both
read times. The gated bit retained A for 320 ticks in 64/64 runs,
accepted B from the live fast output on an explicit write, and recalled
B after both 20 and 320 ticks in 64/64. A locked copy still read A in
all cases. Fast and gated parts are copies of one shelved bit checkpoint.

All three relay checkpoints carried A on every configured first return
at both densities, including the two separate 24-slice copies. The
decision threshold was correct sign and magnitude above .30. At query
ages where a layout has no first return, the fixed nearest-length
selection can still pick up parts of the circulating packet.

| Layout | 8 ticks | 16 ticks | 24 ticks | 32 ticks | Total |
|---|---:|---:|---:|---:|---:|
| Zeta 8/24/24 | 192/192 | 192/192 | 192/192 | 16/192 | 592/768 |
| Doubling 8/16/32 | 192/192 | 192/192 | 16/192 | 192/192 | 592/768 |

Both use 56 relay slices and three joins. The predicted overall advantage
for doubling did not occur. The exact demand schedule determines which
layout is preferable.

The open arm used three frozen checkpoints at 1× density. The warm
whole-arm six-tick write recalled A with pattern scores .27/.45/.59 at
320 ticks (1 minus squared error divided by target power). It recalled
B with scores .07/.33/.40 after another 320 ticks. The root-only scores
were below zero in all seeds at both waits. Warm three-tick writes were
weaker. Starting from zero immediately before the first three-tick
write raised the A scores to .93/.92/.67, but a second three-tick write
while the arm was live picked B in 0/0/22 of 32 cases at 320 ticks.
Changing only the write duration failed to give a robust analog hold
and overwrite. The digital hold succeeds through one explicit input
port on a closed ring.

The earlier six-tick and matched three-tick screens preceded the cold
and gated controls. The final run repeated both write widths with
those controls in the same board.

[First screen](../../ribbon/results/memory_tiers_20261211_screen.json) ·
[Three-tick screen](../../ribbon/results/memory_tiers_20261211_three_tick_screen.json) ·
[Raw final data](../../docs/volume/results/memory_tiers_20261211_board.json) ·
[Replay](../../docs/volume/memory-tiers.html)
