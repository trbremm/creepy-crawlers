## 2026-12-12 21:13 — Field parts compile at half, one and two density; the fly adder from the shelf


Continues log/2026-12-12/2103 (generic strip kernel, PR 184, merged). Owner 21:11: "Let's continue on the compiler?"

**Design and prediction.** Field parts (library/fieldpart.py) run in the same CloudStrip arithmetic as DenseStrip (W, base, A, field writes, arrow readout); only the placement differs (the field is resampled at each density). So the strip exporter should take them with no change to the compiler or the native kernel, and one checkpoint should give one export per density. Prediction: all ready field parts export and replay their school runtime to ~1e-16 at ½×, 1× and 2×; the compiled field adder keeps adding at ½× (its datasheet: 0.05-0.08 at ½×, 0.03-0.04 at 1-3×). What would change my mind: a replay error above 1e-10 (CloudStrip differs somewhere), or the ½× adder losing the sum.

**Code.** `volumes/strip.py`: reads FieldPart checkpoints (H, sheets, state) and samples them with CloudStrip at the export density (numpy default_rng(0), jitter 0.05). `volumes/boards/strip_fly.json`: the five-adder fly board on fsum_L1H3_s1 from the shelf at 2× (the toy's own board reads docs/fly/fly_field.js; same field part, another sampling: rng 1000+seed there).

**Run.** `python -m volumes.strip export --ready` (1×) then ½× and 2× for every ready field part whose density block says it passes there. Main had 103 ready parts by now.

**Numbers.**
- 72 of 103 ready parts fit the kernel (50 strip parts + 22 field parts). Still refused: two out slices (gear, leg), rings of columns (steer, bearing, choose), habituation and tentacle parts (no strip layout), tensors.
- 116 exports (72 at 1×, 22 at ½×, 22 at 2×), 7.1 MB. Every one replays its school runtime through the compiler within 1e-10 (test_strip, 10.7 s); strip_fly board native at 2×: max 5e-16.
- Compiled field adder, RMSE against a+b one tick late on the probe drives (smooth / steps): s1 ½× 0.062 / 0.018, 1× 0.045 / 0.017, 2× 0.036 / 0.028; s3 ½× 0.057 / 0.025, 1× 0.043 / 0.022, 2× 0.034 / 0.020. The old 16-point sum_avg_s1 at 1×: 0.057 / 0.019. As predicted: the field adder holds at ½×.

**Caveats.** Fixed probe inputs, 32 ticks per case, one placement per density (rng 0), two seeds of the adder. Nothing live. The door's `compiles` count waits on PR 182 (reads volumes/boards/strip/).

**Next.** Arrow glue ops in the wiring (gain, rotate, clip, component) so the toys' hand-written gains move into boards; ask the toys thread which ops the fly and biped need first.
