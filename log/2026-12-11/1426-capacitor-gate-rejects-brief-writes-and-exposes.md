## 2026-12-11 14:26 — Capacitor gate rejects brief writes and exposes repeat threshold

Ran the frozen four-slice shelf bit at 1× and 2× with three placements
each. Each configuration received the same 32 paired amplitudes and
signs per scenario. Counts pool 192 evaluations per scenario and
method from one trained bit. The gate threshold was .45, with a
six-tick ±.8 write. The capacitor retained .75 of its charge per tick.

```sh
python memory/capacitor_gate.py docs/volume/results/capacitor_gate_20261211_reset.json
```

| Incoming B | Native bit | Raw threshold gate | Capacitor | Capacitor with reset |
|---|---:|---:|---:|---:|
| One tick | 170 | 192 | 0 | 0 |
| Two ticks | 192 | 192 | 0 | 0 |
| Two spaced pairs | 192 | 192 | 0 | 0 |
| Alternating A/B | 0 | 192 | 0 | 0 |
| Four ticks | 192 | 192 | 180 | 180 |
| Six ticks | 192 | 192 | 192 | 192 |
| Ten ticks | 192 | 192 | 192 | 192 |
| Six ticks with one dropout | 192 | 192 | 180 | 180 |
| Rapid two-on/two-off | 192 | 192 | 162 | 0 |

Entries count B recalls after 320 ticks out of 192. All bits held A
before the test cue. For the two capacitor variants, every blocked
cue left A intact without a transient B read. Successful sustained
inputs triggered a write two to four ticks after onset. The native
bit admitted 170 one-tick cues, retained A for five, and was below
the read threshold on the remaining 17.

The plain capacitor accumulates evidence across short gaps. Clearing
charge after two consecutive silent ticks blocked the rapid pairs
without changing any other result in this screen. The reset uses the
input port's exact zero. Noise during nominal gaps and other trained
bit checkpoints were outside this test.

[Raw trials](../../docs/volume/results/capacitor_gate_20261211_reset.json) ·
[Replay](../../docs/volume/memory-tiers.html#capacitor)
