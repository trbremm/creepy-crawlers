## 2026-12-09 13:54 — Decision volume step 6: an up/down integrator (two-way relay)


Owner 12:46: "do it" (build the integrator for hunger and fatigue; owner earlier: "the better integrator will solve a lot of things").
Thread: decision volume (decide/, PR 82). Step 6 of decide/PLAN.md: replace the hunger and fatigue SCAFFOLDS (read straight from the body)
with an integrator part that counts what the bug senses (time without food, meals, effort, stillness).

**Design.** An up/down counter by shape: a chain holding a thermometer code (a run of +0.8 arrows from the head, then -0.8).
UP tick = the chain steps once with +0.8 in at the head; DOWN tick = the end-for-end mirror chain (same points and state, links'
direction term negated, G -> -G) steps once with -0.8 in at the tail. Not stepped between ticks, so it holds with no leak.
Level = mean arrow x over the chain, rescaled 0..1; no trained read-out. Ticks = the only hand part (a rate sense as spikes).

**Bench 1, shape only (decide/integrator.py, shelf relay_avg_s3 + its mirror, 16 slices, clamped random walks, 32 x 400 ticks):**
level RMSE 0.22 at 1x, 0.11-0.20 at ½x, 0.19-0.22 at 2x, 0.20-0.24 at 3x (full range = 1). ✗. Profiles: forward fills cleanly
(+0.8 flat after 16 ups), the mirror carries backwards but sags (0.2 near the tail, 0.84 at the head after 20 ticks).
Why: the relay's points sit in the upstream third of each slice (z 0.12-0.37, two at 0.95-0.99), so its mirror is a different part.
Control: a symmetrised point set (each point also at 1 - z) makes the two ways exact mirrors, but then neither way copies (values 0.1-0.6, signs flip).

**School (library/twoway.py):** teach one part both ways at once. Shared state; forward tick = the part, backward tick = the part with
G negated; target = an exact shift register, one slice per tick. Warm start from relay_avg_s3. 12 slices, T 40, batch 32, Adam lr .003,
3000 steps, density 1x for 800 steps then 0.5-3x with jitter (the project rule), averaged links. Half the batch thermometer strings,
half random values (a general two-way tape, could serve the Turing machine). Seeds 1-3, run in the cloud container in parallel.
Bar: counter level RMSE < 0.05 at 16 slices (longer than trained) at ½x-3x.

**Predictions.** 2/3 seeds pass the counter bar at 1x-3x; ½x worse (as every chain part). The random tape stays imprecise
(RMSE > 0.15: the relay itself is only RMSE .11 at 12 slices). Then the board: hunger/fatigue from two counters, the gates unchanged;
points within the board noise (±1.7) of the scaffold boards, since 16 levels (1/16 steps) are finer than the gates' slopes.
