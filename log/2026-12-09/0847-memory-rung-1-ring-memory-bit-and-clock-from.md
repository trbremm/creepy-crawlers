## 2026-12-09 08:47 — Memory rung 1: ring memory bit and clock from the shelf relay, set-reset latch from relay ring + override (design, first probe, predictions)


Thread "Build memory skills for refined cognition" (owner 12-09: memory is the first rung of refined cognition: hold a choice, remember
where things were, later choose between skills). Focus: the general memory primitive (the antenna commit is shared with the
hand-rule thread). Plan: `ribbon/PLAN_basic_volumes.md` §1–2 (ring memory bit / clock), done as an **operation on shelf parts first**,
a school only if the operation fails.

**Probe already run (honest order: this probe ran before this entry was written; it is a read-only check of shelf parts, no training).**
`/tmp` probe, now `memory/ringbit.py` (below). A shelf relay chain of n slices closed into a ring through **one join** (field slice 0
gets the last slice's arrow x one tick late; open strip, so the only way round is the join; an earlier try with `Strip(loop=True)`
also linked slice n to slice 1 directly across the field, which bypasses a seam: not used). Write: the join is forced to v for n+6
ticks, then released; read slice n/2+1 after 600 ticks.
- `relay_avg_s3`: **memory bit** at n = 4, 8, 16, 32 and density ½, 1, 2, 3: every write |v| ≥ 0.6 kept its sign (resting ±0.7–0.95);
  weak writes (|v| ≤ 0.3) fall to 0 or keep sign depending on n (threshold ~0.15–0.3: hysteresis). With a **half-turn seam** on the
  join: a **clock**, amplitude 0.84–0.90, period 10.1 / 18.7 / 36.0 / 70.8 at n = 4 / 8 / 16 / 32 (2(n+1) = 10 / 18 / 34 / 66).
- `relay_dens_norm_s2`: same, cleaner (every write ≥ 0.15 kept at n 4–32; clock period exactly 2(n+1)).
- `relay_dens_norm_s3`: memory at n ≥ 8 (rest ±0.6–0.78), fails at n = 4; clock at n ≥ 8.
- `relay_avg_s2`, `relay_dens_norm_s1`: no memory (drift / decay to 0). Summed `relay_s1–3`: memory at 1× only, break at ½×–3×.
- So: **2 of 5 averaged relay seeds are a memory bit and a clock at every size and density tried, by operation alone** (3 of 5 at n ≥ 8).

**Analog side probe (fails):** the arrow adder `sum_avg_s1/s2` looped on itself (a = own output, b = step) as a vector store: a stored
arrow of 0.4 shrinks to 0.18–0.46 and its direction falls to a few fixed directions (mean error 45° in 7 of 8 runs). An analog
vector memory is not free; the digital bit is. (A place memory will need a code of bits, not one analog loop.)

**Next run: the set/reset latch from two shelf parts, no training** (`memory/latch.py`).
Ring = relay ring of n; its join is fed by the shelf **override** cell [F(s), P, F(c)] (s' = clip(s + 2c)), s = the ring's last slice,
c = the write line. So c = 0 passes the bit round; a pulse c = ±0.3–1 for 2–10 ticks sets it. Teacher: sign of the last write.
Score: share of ticks whose read-out sign equals the teacher, skipping n + 12 ticks after each write; also the weakest pulse that writes.
Arms: relay {avg_s3, dens_norm_s2, dens_norm_s3} × override {s1, s2, s3}; n = 4, 8, 16, 32; density ½, 1, 2, 3 (jittered, both parts).
**Predictions:** relay avg_s3 and dens_norm_s2 with any override: ≥ 99% at 1×–3× and n 8–32, ≥ 95% at ½×; dens_norm_s3 fails at n = 4.
Writes of |c| ≥ 0.3 for ≥ 3 ticks always set the bit. Holds 2,000 ticks (no decay).
