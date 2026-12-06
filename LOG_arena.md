# Arena branch log

Every line of branch `arena`'s `LOG.md` that was not in main's log at the point where that branch last merged main (`6bc2b3c`, 2026-12-03), kept apart from `LOG.md` when the branch was merged into `main` on 2026-12-06. Unchanged text; it includes that line of work's own entries from 2026-12-01 on (millipede thread, spider arena, arena scenarios, sweep arena), some of which may also appear in `LOG.md`.


---

# Parallel line of work: Claude project thread (merged 2026-12-02 on branch `combine/project-milli-vibe`)

The entries below were written in a separate Claude project ("creepy-crawlers"), in a copy of this log that split off
after the 2026-12-01 15:30 entry above. They ran at the same time as the entries above from 2026-12-01 16:00 on, so their
times interleave with them. They are copied here unchanged, except that the project's `walk/brain.py` and
`walk/brain_anim.py` are now `walk/brain_milli.py` and `walk/brain_milli_anim.py` (this repository already had a different
`walk/brain.py`). Read the names in these entries with that rename in mind. The combination itself is described in the last entry.

## 2026-12-01 ~15:00–15:45: millipede, a segmented crawler driven by a volume of segment cells (Claude, project thread "Add millipede segments")

Owner: "use the volumetric network to enhance the creepy crawlers to have segments like millipedes". REVIEW 15:45 item 4. Ran in a cloud container (4 CPU cores, numpy), not on the experiment PC. No existing file was changed.
**New files (`walk/`):**
- `milli.py`: chain of n segments, one leg pair each, bending joint between segments (±0.5 rad). Same leg geometry, joints and quasi-static friction physics as `crawl.py`; foot and segment velocities caused by bending enter the slip minimisation, so bending can move the body. **Support differs:** a segment is held up if, among its own and its two neighbours' legs, at least one left and one right foot grip; an unsupported segment drags at its own centre (weight 10). Displacement = centroid of the segment centres. Check: 3 rigid segments, hand alternating gait 24.3 m (crawl.py 6 legs: 23.6 m); speed is the same for 3–20 segments (alternating 24.3 m, all-together 11.8 m).
- `milli_es.py`: the controller is a 1-D volume along the body, one identical cell per segment wired only to the cells in front and behind. Each cell = the crawler's 26-parameter leg rule (own-segment belly input instead of whole-body) + a shared 13-parameter bend unit (phases of the 4 legs it joins, own and neighbouring bends, command). Kinds: `frozen` (leg rule copied from a 6-legged crawler, stiff body, nothing trained), `bend` (leg rule frozen, only the bend unit trained), `tune` (both trained, leg rule as start), `stiff` (leg rule trained, stiff body), `scratch` (both from random). Same ES as crawl_es (pop 64, 100 gens, 300 steps, train on 10 segments). Leg-rule sources: seed 1 → crawl_leg_6_1, 2 → crawl_leg_6_2, 3 → crawl_leg_6_0_smoke (the 41-gen smoke run; no seed-3 crawler exists). Env `WAVE=2,3,4,6,8` fixes the same-side phase offsets to a dialled wave length per generation.
- `milli_knob.py` (wave-length dial probe, no training), `milli_anim.py` (GIFs; env `KNOB`), `milli_torch.py` (GPU/batched version, below).

**Results, 3 seeds each, 20 fresh seeds per test, distance in 6 s; columns: 10 segments / 40 segments / 4 segments (same weights), belly down on 10, same-side lag per segment on 10:**

| kind | trained | seed 1 | seed 2 | seed 3 |
|---|---|---|---|---|
| frozen | 0 | 11.9 / 11.5 / 15.7, 22%, +0.92 | 22.9 / 27.2 / 17.9, 7%, +2.28 | 26.6 / 22.4 / 27.4, 3%, −3.13 |
| bend | 13 | 11.4 / 8.3 / 13.1, 22% | 29.6 / 29.4 / 23.3, 7% | 33.5 / 21.9 / 35.4, 3% |
| tune | 39 | 29.3 / 27.6 / 30.1, 2%, +3.08 | 37.8 / 35.2 / 38.7, 1%, +3.13 | 38.1 / 32.7 / 38.8, 1%, +3.14 |
| stiff | 26 | 31.8 / 31.6 / 32.0, 1% | 30.5 / 30.0 / 30.6, 1% | 30.9 / 30.5 / 31.0, 1% |
| scratch | 39 | 26.8 / 24.8 / 27.1, 4% | **−0.2** (stuck, all feet down) | 36.1 / 32.9 / 37.3, 1% |

- **The 6-legged crawler's leg rule runs a millipede with no retraining** (frozen: 12–27 m on 10 segments, 3/3 seeds, still working on 40 segments). In two of three seeds it forms a travelling wave that is not the crawler's alternation: lag 0.92 rad/segment (wave length 6.8 segments) and 2.28 (2.8 segments), coherent along the body (coherence 0.97–0.99). These are the most millipede-like gaits found; they are also the slowest.
- Adding a learned bend unit on top of the frozen legs: +29% and +26% in seeds 2 and 3, −4% in seed 1. Small and mixed.
- Whenever the legs are trained (tune, stiff, scratch), ES goes to the alternating gait (lag ≈ π, wave length 2 segments) in 8/8 working runs: fastest under this physics. Bending in `tune` is worth −8%, +24%, +23% vs `stiff`: not established.
- Transfer vs scratch: tune 3/3 work (29–38 m), scratch 2/3 (one run stuck at 0). Hint that the transferred skill makes training reliable; 3 seeds is too few to say more.
- All trained volumes run unchanged on 4–40 segments with at most 20% loss; one leg removed costs about 25%.
- Steering command (never trained): no consistent turn; sign flips between seeds. Not working yet.

**Wave-length dial.** Probe on `tune_2` (overwrite the same-side offsets, 10 seeds): the wave follows the dial exactly (coherence 1.00), but speed falls with longer waves: k = 2/3/4/6/8/12 segments → 37.9/27.0/18.2/7.6/5.4/3.1 m, belly down 1% → 68%. With duty ≈ 0.5, long waves leave whole stretches without a left or a right foot down.
Trained with the dial (`KIND=tune WAVE=2,3,4,6,8 GENS=150`, 3 seeds): faster at long settings (k = 12: 21.8, 9.8, 13.2 m vs 3.1 before), but mostly by **resisting the dial**: seed 1 keeps a lag of 2.5–3.0 rad whatever the setting; seeds 2–3 follow partly (k = 12 gives lag 1.16 and 0.95 rad, target 0.52). Fitness rewards only speed, so the legs learn to override the coupling. A dial that holds needs either a wave-matching term in the fitness or the dial as an input the legs can use (e.g. to raise duty factor).

**GIFs** (`walk/results/`): `milli_frozen_2_S16.gif` (untrained transfer, 2.8-segment wave), `milli_tune_2_S16.gif`, `milli_tune_2_S40.gif` (alternating), `milli_tune_1_wave_S20_wave6.gif`, `…_wave12.gif`, `milli_tune_2_wave_S20_wave4.gif`.
Results: `walk/results/milli_*.json`, logs `walk/results/logs/milli_*.log`, weights `walk/runs/milli_*.npz`.

**GPU version** (`walk/milli_torch.py`): same physics and controller in torch, whole population as one batch. `python milli_torch.py check` gives the numpy trajectory to 6 decimals (10 segments bending, 16 segments stiff). Final tests reuse `milli_es.score`, so numbers are comparable. Copied with the whole project to the owner's laptop (Documents\creepy-crawlers) to run on its GPU.
**Next:** dial as an input + wave-matching fitness (a gait-style control for animation); train steering; more seeds on the GPU.

## 2026-12-01 ~16:30–18:00: millipede physics fix, laptop GPU runs, snakes and snails (Claude, project thread "Add millipede segments")

### Correction: integration error in `milli.py` (now v2)
- The first version moved the head frame with a first-order update and took lever arms at the start-of-step shape. Whenever the body bends this is badly off: hand gait + bending wave on 10 segments gave 5.4 m at dt 0.02 and 22.0 m at dt 0.005. Fixed by lever arms at the midpoint shape and an exact rigid-motion update; now 26.4 / 27.2 / 27.1 m at dt 0.02 / 0.005 / 0.00125. Stiff bodies were barely affected (24.3 vs 24.7 m).
- **The 15:00–15:45 results that involve bending (bend, tune, scratch, wave) are unreliable.** Re-run with v2 using `milli_torch.py` on the cloud CPU (float32, different noise draws than the numpy runs), 3 seeds each, `results/milli_*_v2_torch.json`. Distance in 6 s on 10 segments (40 segments):

| kind | seed 1 | seed 2 | seed 3 |
|---|---|---|---|
| frozen (no training) | 11.9 (11.5) | 22.9 (27.2) | 26.6 (22.4) |
| bend | 11.6 (11.2) | 21.8 (25.7) | 27.3 (22.9) |
| tune | 29.6 (28.9) | 9.3 (5.6) | 34.4 (32.6) |
| stiff | 30.8 (30.8) | 30.8 (30.3) | 31.5 (31.4) |
| scratch | 30.5 (29.8) | 0.6 (0.6) | 19.1 (0.0) |

- Revised conclusions: **bending adds nothing** with the legs frozen (bend ≈ frozen in 3/3; the earlier +26–29% was the integration error). Training legs + bend is less reliable than legs on a stiff body (tune 1 poor of 3, stiff 3/3 at 31 m). Transfer still beats scratch on reliability (scratch: 1 stuck, 1 that only works on 10 segments). The untrained transfer and its travelling waves (6.8 and 2.8 segments) are unchanged. Steering is still untrained and does not work.
- The wave-dial training was also re-run (`milli_tune_*_wave_v2_torch`); not analysed yet.

### Laptop GPU runs (owner's laptop, RTX 5060 Laptop 8 GB, torch 2.11 cu128, Python 3.12 in `.venv`)
- These used the **pre-fix** `milli.py` (v1). Files: `results/milli_*_gpu.json`, logs `results/logs/*_gpu.log` on the laptop copy (`C:\Projects\Personal\creepy-crawlers`).
- Equivalence check passed (numpy = torch to 6 decimals).
- Speed, `KIND=tune`, 20 generations: POP 64: GPU 166 s, CPU 25 s. POP 1024: GPU 31 s, CPU 107 s. The GPU pays off only for large populations (kernel-launch overhead per physics step); timings swung a lot (equal runs 113–445 s).
- POP 64 (v1): 30.3 / 7.6 / 26.6 m on 10 segments. POP 512, 2 episodes per candidate (v1): 30.7 / 39.4 / 13.5 m. Big populations did not make training reliable (1 poor seed in each set).

### Snakes and snails (`walk/worm.py`, `worm_es.py`, `worm_torch.py`, `worm_anim.py`; all new)
- `worm.py`: legless chain of segments (0.5 m each), bending joints (±0.6 rad), contact at each segment centre, same quasi-static friction physics with the v2 integration. **Snake:** anisotropic friction (sideways 10, forward 1, backward 1.5). **Snail:** each segment sets its grip (friction 0.05 gliding to 1 gripping) and stretches its length by ±30%.
- Checks with hand gaits (10 s): snake serpenoid wave head→tail 16–27 m, tail→head goes backwards, standing wave ≈ 0 with symmetric friction (5 m with the forward/backward asymmetry, as expected). Snail peristaltic wave 3.5 m, direction set by wave direction × whether it grips while short or long, independent of length (8–20 segments).
- Controller: one 38-weight cell per segment (phase oscillator coupled to the cells in front and behind; outputs bend, stretch, grip). `cell` outputs velocities, `cellt` outputs targets the joint tracks. Control `sine`: open loop, separate parameters per segment (109 for 12 segments). 12 segments, 100 generations, 300 steps (6 s), 3 seeds each.

| | seed 1 | seed 2 | seed 3 |
|---|---|---|---|
| snake, cell | 3.4 | 4.3 | 5.1 |
| snake, cellt | 4.3 | 5.8 | 4.4 |
| snake, cellt, 300 gens, sigma 0.2 | 4.3 | 5.2 | 4.4 |
| snake, cellt, started from a designed bending wave (INIT=serp, torch) | 13.8 | 12.1 | 12.9 |
| snake, sine (control) | 18.6 | 7.8 | 19.9 |
| snail, cell | 6.5 | 6.6 | 6.7 |
| snail, cellt | 5.6 | 11.1 | 6.0 |
| snail, sine (control) | 12.7 | 6.6 | 7.2 |

- Snakes: from random weights the cells settle on a low-amplitude wiggle (4–6 m), and longer training does not help. Starting from a designed head-to-tail wave (1 Hz, 1/8 cycle per segment, untrained 7.6–12.2 m with much veering) gives 12–14 m in 3/3, with a coherent wave of 7–10 segments. It does not transfer to other lengths (20 segments 3–9 m, 32 segments ≈ 0): the per-segment lag is fixed, so a longer body carries more wavelengths. The open-loop sines are still faster in 2/3 seeds but are tied to one length.
- Snails: cells and sines are comparable (5.6–11.1 vs 6.6–12.7 m); the best cell (cellt seed 2) also works on 6 and 20 segments (5.1, 12.2 m). Untrained steering does not work for either.
- `worm_torch.py check`: snail matches numpy exactly; snake to 4e-5 m (the forward/backward friction switch is a threshold).
- GIFs: `walk/results/worm_snake_cellt_1_serp_torch_S12.gif`, `worm_snake_sine_3_S12.gif`, `worm_snail_cellt_2_S12.gif`, `milli_stiff_3_v2_torch_S16.gif`.
**Next:** a body-length-aware wave (lag per segment = 2π / body length, learned from a length input) for snakes; steering for all bodies; then different body shapes, per the owner. GPU only for large populations / heavier worlds (obstacles).

## 2026-12-01 ~21:45–23:00: body shapes and steering (Claude, project thread "Add millipede segments"; owner: "Body shape", "Then steering", "Belly penalty should be proportional to body size")

### Body shapes
- `milli.py`: `Millipede.set_shape(seg_len, width, leg_len, legs)`: every segment can have its own length, body width and leg length, and can be legless (its legs never grip). Defaults give the old body exactly (`milli_torch.py check` unchanged). `milli_torch.rollout_batch(shape=...)` matches numpy (beetle: −4.369908 m both).
- **Belly drag is now proportional to the segment's belly area** (length × width / 0.8 × 0.6), per the owner. Same as before for the default body.
- `shapes.py`: named families for testing (uniform, taper = big front/small rear, taper_rev, long_legs 1.6, short_legs 0.6, long_seg 1.2, short_seg 0.5, head = 2 legless front segments, abdomen = legless rear third, wider and longer, gaps = every third segment legless, beetle = short leggy front, long wide legless rear) and `random_shape` for training (smooth random profiles of length 0.5–1.2, width 0.3–1.0, leg length 0.6–1.5, 20% of segments legless).
- `milli_torch.py SHAPES=1`: a random body every generation; the test adds every family and 20 held-out random bodies. `SHAPETEST=1` adds the same test to uniform-trained runs. `shape_rescore.py` re-scores saved runs (`results/shape_rescore_area.json`).
- Distance in 6 s, 10 segments, 10 seeds per family (20 held-out random bodies × 4 seeds), area-scaled drag:

| run | uniform | taper | long legs | short legs | long seg | head | abdomen | gaps | beetle | random held-out |
|---|---|---|---|---|---|---|---|---|---|---|
| frozen 1/2/3 (no training) | 11.9/22.9/26.6 | 12.1/23.3/26.5 | 19.0/36.7/42.6 | 7.1/13.8/16.0 | 9.5/21.5/26.3 | 6.0/5.8/6.0 | 3.1/2.9/2.9 | 10.6/5.2/6.4 | 2.2/2.1/2.1 | 11.6/11.4/13.5 |
| stiff, uniform-trained | 30.8/30.8/31.5 | 30.8/30.9/31.5 | 49.2/49.2/50.4 | 18.5/18.5/18.9 | 30.6/30.7/31.4 | 8.7/6.7/6.8 | 3.9/3.2/3.2 | 16.5/7.1/7.2 | 2.6/2.3/2.3 | 22.4/14.8/15.5 |
| stiff, shape-trained | 30.2/28.1/24.3 | 30.3/28.2/24.4 | 48.4/45.0/38.9 | 18.1/16.9/14.6 | 30.1/28.1/24.3 | 8.9/6.6/5.9 | 3.9/3.2/2.9 | 16.8/9.0/10.3 | 2.6/2.2/2.0 | 22.7/15.4/14.8 |
| tune, uniform-trained | 29.6/9.0/34.7 | 29.6/8.9/34.9 | 47.3/13.3/54.2 | 17.8/5.2/21.6 | 29.5/8.5/34.7 | 8.6/5.4/7.7 | 3.7/0.8/3.6 | 13.7/4.6/8.6 | 2.4/0.7/2.5 | 20.4/5.0/17.1 |
| tune, shape-trained | 27.2/33.7/25.2 | 27.3/33.7/25.3 | 43.4/52.6/39.4 | 16.3/21.0/15.7 | 27.1/33.7/25.3 | 8.2/8.2/7.0 | 3.5/3.9/3.2 | 16.2/10.7/12.4 | 2.3/2.7/2.2 | 20.2/18.8/17.4 |

- **One shared local rule already copes with geometry**: tapering, segment length and body width change almost nothing, and speed scales with leg length (longer legs, longer strides), with no retraining.
- **Legless parts are what hurts** (head −70%, abdomen and beetle −90%): under this physics a segment is held up only by gripping feet on its own or its two neighbouring segments, so a legless stretch longer than one segment always drags, whatever the gait. That is a property of the support model, not of the controller.
- **Training on random shapes did not improve held-out shapes** (stiff: 14.8–22.7 vs 14.8–22.4 m). For legs + bend it made training reliable (3/3 good, vs one stuck seed when trained on the uniform body). 3 seeds each.
- If we want bodies like beetles or spiders to work, the support model needs to change: support by reach (feet within some distance, straddling the segment), so a rigid abdomen can be carried by the legs in front.

### Steering (`milli_torch.py` / `worm_torch.py` `STEER=1`)
- Each candidate gets three episodes, with command −1, 0 and +1 (the command was already an input of the leg rule, bend unit and worm cell, but untrained). Command 0: forward − 0.5 |sideways|.
- First reward (`STEERFIT=gain`: distance + 4 × command × heading change): the bending millipedes (tune) learned to **spin in place** (±12–15 rad, 0 m) and the stiff ones ignored it (±0.1 rad). Runs `milli_{stiff_1,2,3,tune_1,2}_steer_v2_torch`.
- Second reward (`STEERFIT=target`, default): distance − 10 × |heading change − command × π/2| for ±1, i.e. hit a quarter turn in 6 s while still travelling. 150 generations. (`milli_tune_3_steer_v2_torch` was launched after this change, so it is a target run despite its name; it equals `milli_tune_3_steer_v2t_torch`.) Heading change in rad at commands −1 / −0.5 / +0.5 / +1, and straight-line distance (target ±1.57):

| run | turns | straight | distance at ±1 |
|---|---|---|---|
| millipede stiff 1/2/3 | −1.41/−0.68/+0.68/+1.40; −0.99/−0.56/+0.55/+0.99; −1.43/−0.60/+0.60/+1.46 | 29.1/29.5/30.4 | 21–25 m |
| millipede tune 1/2/3 | −1.49/−0.82/+0.46/+1.25; −1.06/−0.50/+0.95/+1.63; −1.53/−2.18/+2.23/+1.54 | 30.1/38.7/37.6 | 28–37 m; **seed 3 turns in place** (0.4 m) |
| snake (from serp-trained) 1/2/3 | −1.45/−0.91/+0.32/+0.80; −0.99/−0.56/+0.48/+1.12; −1.46/−0.97/+0.81/+1.68 | 16.5/15.9/19.7 | 14–24 m |
| snail (from cellt-trained) 1/2/3 | −1.38/−1.31/+0.42/+1.73; −1.10/−0.84/+1.02/+1.49; −1.53/−0.80/+1.68/+1.69 | 4.4/10.0/5.0 | seed 2: 7–9 m; seeds 1, 3 mostly turn in place |

- **Steering works, graded by the command, in stiff millipedes 3/3, bending millipedes 2/3, snakes 3/3, snails 1/3.** Half commands give roughly half the turn. Training to steer did not cost straight-line speed (snakes even improved: 16–20 m vs 12–14).
- Failure mode in the rest: turning in place. A remedy would be a minimum-distance term for ±1 episodes.
- GIFs: `walk/results/milli_tune_2_steer_v2t_torch_S12_cmd+1.gif`, `worm_snake_cellt_3_steer_torch_S12_cmd+1.gif`, `worm_snail_cellt_2_steer_torch_S12_cmd-1.gif`, and shapes `milli_tune_2_shapes_v3_torch_S10_{taper,beetle,random900003}.gif`.
**Next:** a reach-based support model (so legless abdomens can be carried), steering by a continuous command for animation, laptop sync.

## 2026-12-01 ~23:00 – 12-02 ~01:15: steering that works, obstacles and gaps, food seeking, dreamer (Claude, project thread "Add millipede segments")

Owner: "After the steering works well, add obstacles and gaps"; then a queue borrowed from the other session (dreamer port, threat, six bodies, skill capacity), and "after that list make your own browser port leveraging the GPU if useful". The reviewer's `walk/web/` dreamer is not in this copy or on the laptop; the Python dreamer here is written from the review's description.

### Steering, third reward (`STEERFIT=mult`, default now)
- ±1 episodes score distance × max(0, 1 − |heading change − command × π/2| / (π/2)): turning in place and going straight both score 0. 150 generations, 3 seeds each.
- Millipede stiff (`milli_stiff_{1,2,3}_steer_v3m_torch`): turns −1.46/−1.51/−1.48 and +1.43/+1.53/+1.52 rad at ±1 (target 1.57), about half at ±0.5, 19–21 m travelled while turning; straight 27.7/28.2/30.9 m.
- Millipede with bending (`milli_tune_*_steer_v3m_torch`): ±1.51 to ±1.72 rad, 29–34 m while turning; straight 30.8/37.9/34.2 m. **No more turning in place (6/6 millipedes).**
- Snake (`worm_snake_cellt_*_steer_m_torch`, from the serp-trained runs): ±0.83–1.76 rad, 13–18 m while turning; straight 15.3–17.9 m. 3/3, seed 1 under-turns at −1.
- Snail (`worm_snail_cellt_*_steer_m_torch`, 200 gens): seeds 1, 2 graded (±1.58/1.99, ±0.94/1.61 rad) but slow (5–10 m); seed 3 turns left whatever the command.

### World (`walk/world.py`, new; `milli.py`, `milli_torch.py`, `milli_es.py` extended, defaults unchanged)
- Posts (circles): segment centres (radius 0.3) cannot enter; one-sided contact added to the same least squares with weight 1e4, sliding along the post allowed. Feet cannot grip on a post. Gaps (bands): no grip, no belly drag; a segment over a gap that is not held up for more than `FALL_T` = 0.04 s (2 steps) makes the body fall in and stop.
- Support reach (`env.reach`, metres): a segment is held up if a left and a right foot grip on segments within `reach` along the body. Used here with 1.7 (about two segments each way). Default (None) is the old ±1 segment rule.
- Courses (`world.course`): posts (r 0.3–0.7 in a ±1.5 m lane, every 3–6 m), gaps (0.6–1.6 m wide, every 4–8 m), mixed, wall (across the path at 8 m with a 2 m opening 2–4 m to one side), flat.
- Antennae (`ANT=1`, 2 weights appended to the 39): whiskers at the head sense posts ahead-left/right within 1.5 m; command = clip(cmd + tanh(w0 (right − left) + w1 (left + right))).
- numpy and torch agree exactly on posts, gaps and mixed; to 2 cm on the wall (sustained sliding contact).
- Tuning history (all superseded, kept in `results/superseded/`): with a 0.25 s hang allowance every walker crossed even 1.8 m gaps at 5 m/s, so the allowance was cut to 0.04 s and gaps widened to 0.6–1.6 m. The first course runs used the earlier rule and were stopped.

### Courses, 20 fresh layouts each, distance in 6 s, reach 1.7 (`results/course_test_baseline_v4.json`, `milli_*_course_*4_torch.json`)
| run | flat | posts | gaps (fell) | mixed (fell) | wall |
|---|---|---|---|---|---|
| steer-trained stiff 1/2/3 (no course training) | 27.8/28.4/31.5 | 25.7/26.0/27.6 | 13.1 (90%) / 8.8 (100%) / 7.5 (100%) | 10.3/8.4/8.3 (95%) | 7.4 (stuck) |
| steer-trained bending 1/2/3 | 31.5/39.2/36.9 | 28.5/35.5/34.3 | 15.0 (90%) / 8.6 / 10.2 (100%) | 9.6/11.5/9.2 (100%) | 7.5–10.1 |
| antennae only trained (2 weights, start 2.0/0.5), 1/2/3 | 27.8/28.4/31.5 | 25.7/25.2/28.5 | as untrained | as untrained | 7.4 |
| legs + antennae trained on flat/posts/gaps/mixed, 1/2 | 33.7/33.9 | 30.6/30.2 | 18.7 (65%) / 11.1 (100%) | 11.1/10.1 (90%) | 7.4 |

- **Posts are not an obstacle yet**: bodies slide around them and lose only 5–10%, so the antennae have nothing to learn (trained weights drift to ≈0).
- **Gaps of 0.6–1.6 m drop almost everyone**; course training helped one seed (65% falls). Hand gaits show why: with reach 1.7 an alternating gait with 75% duty factor crosses 0.4–0.8 m gaps, nothing crosses 1.2 m+.
- **The wall stops everyone** (no one finds the side opening).
- Next round: boulders that actually block the path (larger, on the path), a reward that counts gaps crossed, and the wall as a steering test with the antennae.

### Food seeking and the dreamer
- `milli_es.food_course`: a chain of food items 4–8 m apart; the command is the bearing error to the next item / 0.8 rad; eaten within 1 m. `milli_torch.py FOOD=1` trains on it (fitness = items eaten + fraction of the way to the next). numpy and torch agree.
- The steering rules (quarter turn per 6 s) are far too gentle to catch food (0–3 items/min: they orbit it). Trained a food rule from each stiff steering rule on a healthy 6-leg body (3 segments), 20 s episodes, 100 gens: `milli_stiff_{1,2,3}_food_torch`. Seed 1 on 6 food layouts, items/min: healthy 6 legs 33–35; 4 legs 34–37; 6 legs with 2 neighbouring lost 4–5; 6 legs with 1 lost 16–23; 12 legs with 1 lost 2–23.
- `walk/dream.py` (new): dreaming = the ES (pop 32, 40 generations, 2 imagined 20 s episodes each, σ 0.05) on an imagined copy of the current body; every 10 generations the dreamed rule replaces the rule in use only if it scores better on 4 fixed imagined episodes; per-body memory returns the original rule when the leg is restored. Rows: 4 legs; 6 legs, 2 neighbouring lost; 6 legs, 1 lost; 12 legs, 1 lost; restore (dream on 6 legs with 1 lost, then the leg comes back). 5 dreamers × 20 food layouts × 60 s per cell. Running: `RULE=milli_stiff_1_food_torch python dream.py` → `results/dream_milli_stiff_1_food_torch.json`.
- Differences from the reviewer's set-up: this is the segmented-crawler physics (support per segment), not crawl.py; the dream budget is counted in simulated seconds (51,200 s per dreamer), not wall-clock.

## 2026-12-02 07:00–07:45 UTC: brain first, then legs (owner's idea)

**Idea (owner):** train the "central nervous system" on a dot that moves for free, with simple eyes and antennae, then put it on the legs.

**Code (new):** `walk/brain.py` (dot world, senses, two brains, ES), `walk/brain_legs.py` (brain drives the legged millipede), `walk/brain_anim.py` (GIFs).
- Dot: speed 4 m/s × speed output, turn rate up to 1 rad/s, radius 0.5 m, 20 s episodes, goal 40 m ahead.
- Fields: boulders (block, dot slides along them), pits (centre inside = fell), wall (row of boulders across, one opening), mixed, all (everything).
- Senses: 9 eye rays over ±70°, 8 m range, each giving closeness of the nearest boulder and of the nearest pit; 2 antennae at ±30°, 1.5 m; goal bearing as sin/cos.
- Brains: `retina` = one small cell shared by every ray (sees its ray and both neighbours, 2 hidden units), 27 parameters; `mlp` = 16 hidden units, 386 parameters.
- Fitness: progress − 10 × fell − 0.5 × seconds pressed against a boulder. ES pop 64, 200 generations, 4 episodes per generation.

**Dot results** (30 test fields per course, seeds 1/2/3; reached goal %):

| brain | boulders | pits | mixed | wall | all |
|---|---|---|---|---|---|
| retina (27 params) | 100/100/100 | 97/97/97 | 80/93/100 | 100/100/100 | 27/90/97 |
| mlp (386 params) | 100/100/100 | 100/100/100 | 93/93/97 | 100/100/100 | 93/97/93 |

- Both learn the task. The retina matches the MLP with 14× fewer parameters in 2/3 seeds; retina seed 1 fails the 'all' course (63% fell into pits).

**Legs:** the food-chasing leg rules (`milli_stiff_{1,2,3}_food_torch`, 3 segments, 6 legs) already turn 1.6 rad/s (seed 3: 2.6) at about 3 m/s, more than the dot's 1 rad/s, so no leg retraining was needed. Each rule's turn rate vs command was measured with constant commands, and the brain's turn is converted to a leg command through that curve. The brain's speed output is ignored (legs always walk at full speed). Boulders become world posts (they block the body); the body falls if its centroid enters a pit. Brain seed k is paired with leg rule seed k. 30 fields per course, 25 s. Reached goal %:

| controller | boulders | pits | mixed | wall | all |
|---|---|---|---|---|---|
| retina brain + legs | 77/100/97 | 93/100/93 | 63/97/90 | 97/100/100 | 30/97/90 |
| mlp brain + legs | 43/63/83 | 100/97/93 | 60/60/93 | 100/100/100 | 83/77/90 |
| goal-only steering (no brain) | 30/23/23 | 33/37/40 (fell 60–67%) | 0/3/3 | 10/13/10 | 0/3/3 |

- **The dot-trained brain transfers to legs with no further training.** On the hardest course ('all') legs reach the goal 77–97% of the time (5 of 6 brains) vs 0–3% without a brain.
- Fell into pits: ≤10% with any brain except retina seed 1 on 'all' (20%).
- Weak spot: boulders for the MLP brains (43–83%). They neither fall nor press; they run out of time, probably because the legged body is longer and turns at a different speed than the dot. Not investigated yet.
- The retina brains transferred somewhat better than the MLPs (on boulders 77–100% vs 43–83%). Three seeds each; suggestive only.

**GIFs:** `results/brain_all_300000_brain_retina_3.gif`, `results/brain_all_300003_brain_retina_3.gif` (dot, brain + legs, goal-only legs on the same field). First versions with a cut-off view in `results/superseded/`.
**Results:** `results/brain_{retina,mlp}_{1,2,3}.json`, `results/brain_legs.json`.

**Dreamer table:** the first background run stopped while idle; restarted 07:15 UTC.
**Next (owner, 07:14):** floor vibration sense: footfalls felt through the ground by each leg, to locate a threat or prey; later look at how these signals are combined with eyes and antennae.

## 2026-12-02 08:00–09:00 UTC: floor vibrations (owner's idea), on the dot first

**Idea (owner, 07:14):** perception through vibrations in the floor; later see how those signals get processed and combined.

**Code (new):** `walk/vibe.py`, `walk/vibe_anim.py`.
- Task: the dot forages (food smell gives the bearing to one item at a time; eaten within 1 m; next item 6–12 m away in a random direction).
- A predator starts 12–18 m away in a random direction and walks straight at the dot at 3 m/s (the dot's full speed is 4 m/s, turning at most 1 rad/s). Caught = within 1 m, which ends the episode. 30 s episodes.
- Senses: smell (sin, cos of the food bearing); eyes (9 rays over ±70°, predator closeness, blind behind); vibration at 6 "feet" on a 2.4 × 0.8 m body.
- Vibration model: 4 footfalls per second; amplitude 1/(1 + d²/4) per foot with 5% noise, held in a leaky trace (half-life 0.2 s). Wave travel time is ignored; only the loudness differences across the body carry direction.
- A check by linear regression shows the 6 foot signals carry the predator's direction: R² 0.75–0.79 for its sine and cosine, from 0.62 at 12–18 m to about 0.85 at 6–12 m.
- Fitness: food eaten − 5 × caught. ES pop 64, 200 generations, 4 episodes each; test on 100 episodes.

**Results** (3 seeds each, 100 test episodes; caught % / food items):

| brain | caught | food |
|---|---|---|
| eyes only (MLP 16, no vibration) | 14* / 41 / 40% | 0.0* / 5.1 / 4.8 |
| vibration MLP, raw foot signals | 31 / 35 / 35% | 5.5 / 5.3 / 5.6 |
| **vibration MLP, foot signals scaled to order 1** (`_norm`) | **7 / 11 / 21%** | 5.9 / 6.3 / 5.6 |
| control: told the predator's true bearing and distance (`oracle`) | 13 / 15 / 18% | 6.3 / 6.3 / 6.8 |
| shared foot cell (`vol`), raw / scaled | 39 / 36 / 29%; 40 / 30 / 32% | 5.0–5.6 |
| shared foot cell, left/right mirrored (`vols`, scaled) | 36 / 33 / 34% | 5.1–5.7 |

\* eyes seed 1 gave up foraging and only runs (0 food).
- **Floor vibration works when fed to an MLP:** caught 7–21% vs 40–41% with eyes only (the foraging seeds), with slightly more food. That is as good as the oracle control, so the MLP gets about all the direction information the feet offer.
- The raw foot signals were too small (log-amplitude differences of about 0.1–0.3) for ES to pick up in 200 generations; scaling them ×5 fixed it. The first runs are kept (`vibe_{mlp,vol}_*`), the scaled ones carry `_norm`.
- **Failure: the shared foot cell (one small cell per foot, votes summed) does not use the feet,** with or without left/right mirroring: 29–40% caught, the same as eyes only. Not yet understood. One possible cause is that turning away needs a front/back × left/right product that summed per-foot votes cannot form. Another is the gating design (alarm × food term).

**GIF:** `results/vibe_vibe_eyes_2_vs_vibe_mlp_1_norm_200004.gif` (same episode: eyes-only brain caught from behind at 3.5 s; vibration brain swerves away twice and eats 9 items). Orange discs = how strongly each foot feels the floor.
**Dreamer table:** running on the laptop GPU since 07:46 UTC (GPU about 2% busy: small batches, CPU-bound); no row finished after 25 min.

## 2026-12-02 09:15–09:35 UTC: why the shared foot cell failed

- New brain `vol2` in `walk/vibe.py`: two-stage volume. Every foot runs the same cell (4 tanh units) on [relative log-amplitude, x, y, rel·x, rel·y, 1]. The outputs are summed over feet (works for any number of feet). A small central cell (8 tanh units) combines the pooled foot features with loudness, smell and eyes. 122 parameters (MLP: 338). `vol2np` = the same without the rel·x, rel·y inputs.
- Results (scaled signals, 3 seeds, 100 test episodes; caught %):

| brain | caught | food |
|---|---|---|
| vol2 | **7 / 18 / 5%** | 6.2 / 6.5 / 5.2 |
| vol2np (no position-weighted signal) | 26 / 19 / 29% | 6.1 / 5.1 / 5.6 |
| (earlier) vibration MLP | 7 / 11 / 21% | |
| (earlier) oracle control | 13 / 15 / 18% | |
| (earlier) one-stage foot cell `vol`/`vols` | 29–40% | |

- **Answer: a shared foot cell works once there is a central stage after the pooling.** Feet weight their own signal by where they sit on the body (rel·x, rel·y: a local "louder here, and I am a front-left foot"); the sum over feet then holds the direction of the source; a central nonlinearity turns that into flee-or-forage. It matches the MLP and the oracle with about a third of the MLP's parameters.
- Without the position-weighted inputs, the two-stage volume is half as good (19–29%). Without the central stage (summed votes straight to the turn), the feet are not used at all.
- This is the owner's "how the signals get processed and integrated": local weighting at each foot, pooling along the body, central decision.

## 2026-12-02 09:40 UTC: dreamer table batched (owner approved)

- The laptop GPU run of `dream.py` was too slow: no row after 1.5 h, about 8 h projected, GPU about 2% busy. Cause: each dreamer ran alone with 32 candidates, and each food layout ran as its own batch.
- `walk/milli_torch.py`: `rollout_batch(food=...)` now also accepts one food course per row (B, K, 2). The old (K, 2) form is unchanged.
- `walk/dream.py`:
  - `food_rate` runs all rules × food layouts as one batch.
  - New `dream_all` runs all dreamers in lockstep. It uses the same per-dreamer noise, imagined episodes and comparisons as `dream()`, which is kept.
  - Check: the same food counts as the numpy rollout (12 and 24 items/min on two layouts), and `dream_all` gives the same rule as `dream()` for dreamer 1 (allclose).
- The unbatched laptop run was stopped. Restarted as `TAG=_gpu_batched` (results/dream_milli_stiff_1_food_torch_gpu_batched.json).

## 2026-12-02 ~13:00 UTC: inside the vibration brains (first look)

- `walk/vibe_probe.py` (new): puts the predator at fixed bearings and distances with steady foot signals and reads the brain's turn; `results/vibe_probe_*.json`.
- Episode statistics over 30 test episodes each (turn correlated with food side, sin(food bearing), and with "away from the predator", −sin(predator bearing)):

| brain | predator < 6 m (fraction of time) | corr(turn, food side), near | corr(turn, away from predator), near |
|---|---|---|---|
| vibration MLP seed 1 | 88% | +0.87 | −0.63 |
| two-stage foot volume seed 3 | 87% | +0.88 | −0.80 |
| eyes only seed 2 | 89% | +0.74 | −0.24 |

- Both vibration brains keep foraging with the predator close behind (within 6 m almost 90% of the time). The predator is slower, so the dot does not have to break off.
- The turn follows the food strongly in all three. The vibration brains add a strong turn component tied to the predator's side, and its sign is *towards* the predator's side, not away. A guess is that this is jinking: a sharp turn towards the side puts the slower pursuer abeam instead of behind. Not verified.
- Eyes play no part in the foot volume: zeroing them changes no probed turn.
- Static probes are hard to read: with food ahead and the predator far, both brains turn hard left in the probe (they spend 64–66% of the time at |turn| > 0.9 in episodes too). They forage in tight curves and use speed. A proper analysis should look at trajectories, not single states.

## 2026-12-02 ~14:00 local: the two lines of work combined (branch `combine/project-milli-vibe`)

Two Claude sessions worked from the same starting log since 2026-12-01 ~15:30 without seeing each other. This branch puts
them together on top of `main`. Nothing on `main` was changed in place except `walk/vib.py` (an added brain, the existing
one is untouched and gives identical results) and this log.

**What each side has that the other did not**
- This repository (`main`): the leg-rule crawler line: leg2/leg3 rules, mixed-body training, scaling with body size and
  length (`scale_*`), chains, target steering (`legg`), obstacles with feelers and whiskers, flee, foraging with hunger and
  fear, the dot brain on legs (`brain.py`), mini skills (`skills.py`), slopes, claws, self collision, reverse/stop drive,
  the map lobe, floor vibration with arrival order (`vib.py`, queued, no results yet), and the reviewer's JS labs.
- The project thread (added here): the millipede (`milli*.py`: a volume of segment cells, any number of segments, GPU
  simulator `milli_torch.py`), snakes and snails (`worm*.py`), body shapes (`shapes.py`), steering, courses with boulders,
  pits and walls (`world.py`, `course_test.py`), food seeking, the dreamer (`dream.py`, batched), the dot brain for the
  millipede with a shared-ray "retina" (`brain_milli.py`, `brain_legs.py`, `brain_milli_anim.py`), and floor vibration on
  the dot with a predator (`vibe.py`, `vibe_probe.py`, `vibe_anim.py`) with results.

**Overlaps, kept side by side**
- *Brain first, then legs.* Both sides did it and both found that the dot-trained brain transfers to legs unchanged
  (here: `legg` crawler, 5 senses, 43 parameters; project: millipede, 9 eye rays, retina 27 parameters vs MLP 386).
  The two are complementary: one shows it on the 6-leg rule crawler, the other on the segmented millipede.
- *Floor vibration.* Different questions. `vib.py` (here): find a thumper; direction must come from the ORDER in which
  the ring reaches the feet; the brain also gets ground flags and its own footfalls. `vibe.py` (project): flee a chasing
  predator while foraging; direction from LOUDNESS differences. The project's finding: a single foot cell shared by all
  feet works only with (a) position-weighted inputs at each foot (signal·x, signal·y) and (b) a central stage after
  pooling over feet; then it matches an MLP and an oracle with a third of the parameters.
- `crawl.py`: both sides added the same belly-scaling switch (`BELLYSCALE`); `main`'s version is kept (it also has slopes,
  claws and self collision, all off by default). `crawl_es.py`, `crawl_anim.py`: `main`'s versions are supersets.
- `REVIEW.md`: the project's copy is an older prefix of `main`'s; `main`'s is kept.
- `results/logs/crawl_leg_3.log`: the project's copy is the complete one (ends with the final test line); it replaces `main`'s.

**New combination in code: `KIND=footvol` in `walk/vib.py`.** The project's two-stage foot volume, put into this
repository's vibration world, which is the owner's "the legs sense the sound and let the central brain decide" (11:38).
Each foot runs one shared cell (4 tanh units) on [signal, on-the-ground flag, x, y, signal·x, signal·y, 1]; the cells
are pooled over feet; a central recurrent stage (same as `Brain`: 10 units, half quick, half slow) gets the pooled
features and the belly and gives the turn. 199 parameters (the `rnn` brain: 251). Unlike the `rnn` brain it needs no
front/middle/back subsampling on 12 legs: every foot reports. Question it answers: does the shared foot cell plus central
stage also work when direction is in arrival order (needs memory, which only the central stage has)?
- Checks: the default `KIND=rnn` gives bit-identical gains to `main`'s `vib.py` (dot; flags hidden; order removed; 6 and
  12 real legs). A 2-generation smoke run of `KIND=footvol` completes all tests, including 12 legs.
- **Not run yet** (the laptop GPU and CPU are busy with the dreamer table). To run, after the queued `vib.py` runs:
  `KIND=footvol SEED={1,2,3} GENS=150 python vib.py` → `results/vib_footvol_<seed>.json`, compared with `vib_<seed>.json`.

**Files from the project that are not in this branch:** `walk/dream_old_unbatched.py.txt` (superseded) and the sync
zips. Vibration result JSONs and weights are included for the MLP and the two-stage volume (`_norm`); the other `vibe_*`
runs (eyes, oracle, vol, vols, vol2np) and the vibration GIF are in the project library only.

**Update, 2026-12-02 evening: `main` merged again (up to 0fb7ba3, "Smoothing check: climb part").** It brings the
skills hug/orbit/seek and listen v2, the map lobe, forage `_drv` and starvation, the reverse `legr2` rule, whisker runs,
the smoothing check, the web page updates, and the first `vib.py` results (entries 14:17 to 19:21 above).
- `walk/vib.py` merged by hand: `main` added `CURR=1` (things start within 45° of straight ahead, widening to all round)
  against the "spin on the spot" trap; this branch's `KIND=footvol` is kept next to it. Both settings work together.
- Bearing on the combination: `main`'s `vib.py` runs (`rnn` brain) were **not learned, 0 of 3**: all three spin on the
  spot, so they say nothing yet about reading direction from arrival order. The project's `vibe.py` did not hit this
  trap, plausibly because its threat chases the dot and food keeps it walking, so walking is rewarded from the start.
  So the footvol run should use the curriculum: `KIND=footvol CURR=1 SEED={1,2,3} GENS=150 python vib.py`, next to
  `main`'s queued `CURR=1 TAG=_cur` runs of the `rnn` brain (`vib_<seed>_cur`), which gives a clean two-brain comparison.

**Update, 2026-12-03 early morning: `main` merged again (up to 46d377d, "Map lobe long wall").** It brings the reverse
and one-sided drive work (`legr2`, `legr3`), pinned turning practice (`pivot.py`, `crawl.py` pin mode), the catalogue of
lobes (`lobes.py`), the combined creature with hand-written and learned arbiters (`creature.py`, `creature_arb.py`,
`creature_anim.py`), the curriculum reruns, the map lobe long wall, and more vibration work (entries 20:30 to 04:52 above).
- `walk/vib.py` merged by hand: `main`'s new `VOWN`, `VDUTY`, `VTRACE` and `VLAG` switches are kept as written; the
  `KIND=footvol` brain is put back on top. Checked: with `KIND=rnn` the gains are identical to `main`'s `vib.py` in the
  default setting, with `VTRACE=0.2`, and with `VLAG=1 VDUTY=1 VOWN=0` (dot, flags hidden, order removed, 6 and 12 legs).
  A smoke run of `VLAG=1 KIND=footvol CURR=1` completes all tests.
- Bearing on the combination: `main` measured (04:17) that arrival order is barely readable at any single moment and
  built the lag organ (`VLAG=1`), which holds per foot "how many steps after the first foot the ring arrived". That is
  exactly the kind of per-foot signal the foot volume was made for: with the lag organ, each foot's `signal·x` and
  `signal·y` inputs already point at the source, and the pooled sum over feet is the direction (the project's `vibe.py`
  finding: position-weighted foot inputs plus a central stage). Suggested run, next to `main`'s `_lag` runs:
  `VLAG=1 CURR=1 KIND=footvol TAG=_lag SEED={1,2,3} GENS=150 python vib.py` → `vib_footvol_<seed>_lag.json`.
  If `main`'s learned follow-up ("a small lobe trained to report the bearing from the raw foot signals") is built, the
  shared foot cell is a candidate for it, since it works for any number of feet.

**Update, 2026-12-03 ~04:25 UTC: `main` merged again (up to 379b168).** Brings the memory schools (`memschool.py`: hold,
latest, bandit on dense/gate/ring lobes), the fine-tune on legs that closes the leg-set gap for trail, REVIEW notes and web
page updates. No code conflicts; this log was the only conflict (appended entries on both sides).

**Update, 2026-12-03 ~08:30 UTC: `main` merged again (up to f657e2f).** Brings the navigation lobe on spinning legs
(3 of 3), the lag-organ vibration results (3 of 3), the hold memory school (6 of 6) with its weights, and the catalogue
update. No code conflicts; this log was the only conflict.

## 2026-12-03 ~08:30 UTC: shared foot cell + lag organ finds the thumper in 2 of 3; better than `main`'s brain on 12 legs

**Runs:** `VLAG=1 CURR=1 KIND=footvol TAG=_lag SEED={1,2,3} GENS=150 python vib.py` on the laptop (about 1 h 55 min
each, three at once) → `results/vib_footvol_<seed>_lag.json`, weights `runs/vib_footvol_<seed>_lag.npz`. Same world,
curriculum, lag organ and tests as `main`'s `vib_<seed>_lag` (entry 06:27 above); only the brain differs.

| metres gained (straight walker: dot −13.2, legs −11.9) | footvol 1 / 2 / 3 (199 params) | `main` rnn 1 / 2 / 3 (251 params) |
|---|---|---|
| dot | 0.5 / **11.1** / **10.9** | 11.9 / 13.5 / 13.5 |
| arrival order removed | −0.5 / −1.7 / −6.1 | −8.0 / −9.2 / −10.9 |
| ground flags hidden | −0.3 / 4.4 / 8.9 | 9.5 / 11.7 / 11.3 |
| legs, leg sets 1 / 2 / 3 | 0.8, 2.3, 1.0 / 10.4, 8.4, 9.1 / 13.0, 10.2, 9.8 | 10.3, 9.1, 9.4 / 11.7, 6.3, 6.2 / 12.1, 8.3, 8.1 |
| **12 legs** (leg set 3) | 1.1 / **6.3** / **9.4** | 2.7 / 4.1 / 4.1 |

- **Learned in 2 of 3** (`main`'s brain: 3 of 3). Seed 1 stayed near 0 throughout (spins), the trap the curriculum
  was meant to remove; one seed of three is within what three seeds can tell.
- The two that learned use the arrival order (removing it drops them below zero) and read it through the foot cell.
- On the dot they gain about 2 m less than `main`'s brain; on 6 legs they are about level (8.4–13.0 against 6.2–12.1).
- **On 12 legs they do clearly better: 6.3 and 9.4 m against 2.7–4.1 m.** `main`'s brain listens only to a front,
  middle and back pair when there are more than 6 legs; the foot cell hears every foot and pools them, which is what it
  was built for. Two seeds and 15 worlds each, so suggestive, not settled.
- They rely more on the ground flags than `main`'s brain (hidden flags: 4.4 and 8.9 vs 9.5–11.7), probably because the
  foot cell uses "this foot is down" to tell a 0.5 "in the air" lag from a real one.
- Reading: a single shared foot cell, weighted by where the foot sits, then pooled and passed to a central stage, works
  on arrival-order hearing too (the project found the same for loudness hearing), and it is the version that scales
  with the number of legs. A candidate for the learned lag organ: train the foot cell alone to report the bearing.
### Reverse, `KIND=legr2 TASKS=fr` (forward + reverse only; 3 seeds, 150 generations, 10 trials per number)
`results/rev_legr2_6_<seed>_ft_fr.json`.

| distance in 6 s | run 1 | run 2 | run 3 |
|---|---|---|---|
| forward steering gain (start → end) | 26.3 → 26.9 m | 26.6 → 26.1 m | 27.5 → 26.5 m |
| drive 1 | 31.1 m | 30.4 m | 30.4 m |
| drive 0.5 | 12.0 m | 22.3 m | 20.9 m |
| drive 0 (path walked; not trained here) | 9.7 m | 6.6 m | 10.2 m |
| drive −0.5 | −22.8 m | +0.6 m | +0.6 m |
| drive −1 | **−30.7 m** (sideways 1.8) | +0.6 m | +0.6 m |
| drive −1 with turn command +0.5 / −0.5 | −6.0 / +6.0 rad | about 0 | about 0 |
| 8 legs / 12 legs at drive −1 | −30.5 / −31.3 m | +0.6 | +0.6 |

- **Run 1 learned to reverse**, as fast as it walks forward, keeping forward steering; it also steers while reversing (never trained; the sense of the turn is mirrored, as when backing a car) and reverses on 8 and 12 legs unchanged.
- Runs 2 and 3 stand still at drive −1, as all three did with the 5-weight rule. So with the stop task removed and the full rule free, standing still is still where 2 of 3 end up. **1 of 3**: reversing is reachable for this rule family but training does not reliably find it.

### One-sided drive, tested before any training (`KIND=legr3`: the same 56 numbers, drive given per side; scalar drive reproduces legr2 exactly, checked on 3 drive values)
Radians turned in 6 s (+ = left) / metres of path, 10 trials:

| | run 1 (reverses) | run 2 (stands still at −1) | run 3 (stands still at −1) |
|---|---|---|---|
| left side at −1, right at +1 | +0.21 rad / 5.8 m | +8.72 rad / 13.3 m | +8.94 rad / 14.0 m |
| right side at −1, left at +1 | −0.25 / 5.9 | −8.73 / 13.3 | −8.91 / 13.9 |
| left side at 0, right at +1 | −0.15 / 18.8 | +7.82 / 14.5 | +8.97 / 14.2 |

- **Steering by holding one side already works, untrained, in runs 2 and 3:** the held side stands, the other walks, and the body turns about 1.45 rad/s towards the held side while travelling in an arc (13–14 m of path). That is as fast as the trained turn command at full strength (about 1.45 rad/s).
- **In the true reverser (run 1) the two sides cancel instead:** left legs walking backward and right legs forward gives almost no turn (0.2 rad) and the body creeps 5.8 m. The gait of each side was only ever trained with the other side doing the same.

### Queued: train it
**Code change** (`walk/crawl_reverse.py`): `KIND=legr3` (per-side drive), task `t` (one episode with (−1, +1), one with (+1, −1); score = radians turned the right way − metres the body centre wandered), `INIT` accepts a 56-number rule.
`KIND=legr3 TASKS=frt TAG=_spin SEED={1,2,3} INIT=runs/rev_legr2_6_1_ft_fr.npz` → `rev_legr3_6_<seed>_ft_spin.json`. All three seeds start from run 1, the only rule that reverses, so they differ only in the training noise; forward steering and reverse stay in the score so they are not lost. Starts when the frozen-feeler control finishes.

## 2026-12-02 20:05 – 2026-12-03 ~01:50 UTC: spider arena, evolution with the top 3 as parents (owner: "an arena of spiders that need to eat each other ... top 3 get their genes mixed", "collect all training there, all of them should have live training", "their bodies could also vary")

- **Code** (branch `arena`, local to the cloud session: main 4b0c292 merged into `combine/project-milli-vibe` 8aa08f8; LOG.md conflict resolved by keeping both sides). Copies are in this folder under `arena/`.
  - `walk/arena.py`: the arena and the evolution loop (see its docstring).
  - `walk/arena_anim.py`: GIF of one generation.
  - `walk/arena_summary.py`: pooled table over blocks of generations.
- **Reused training.**
  - Body: `crawl.Crawler`, 8 legs, run as one batch for all spiders. It uses the whole-body support polygon, so every leg holds the whole body up; this fixes the old weak-spider problem.
  - Batch check: same seeds and commands as the original Crawler + LegGain; maximum difference 2e-14 over 300 steps.
  - Legs: main's `legg` rule, `target_legg_6_3`.
  - Skills: 8 dot-trained skill brains, unchanged at the start. Each sees only the inputs it was trained on:
    - `seek_3` aimed at food, and again (as hunt) at a weaker spider;
    - `flee_2` from a stronger spider;
    - `avoid_3`, `hug_2`;
    - `listen_1_v2` on other spiders' footfall chirps;
    - `warm_3` on food scent;
    - `forage_1_drv`.
  - A new gate (12 drives and senses → 8 tanh → 8 skill weights + bite) mixes the skills' turn commands.
- **Live training.** The gate's output layer learns during life by reward-modulated node perturbation; the reward is the energy change. The learning rate eta and the noise are genes. Darwinian: children inherit genes, not what was learned. `PLAST=0` is the control.
- **Bodies.** 7 genes, each clipped to ×0.61–1.65: size, body length, width, leg length per pair.
  - Size² scales the energy store, bite strength and upkeep.
  - Leg length adds upkeep.
  - Flat-ground speed with the same gait: short legs 3.2 m/s, normal 5.3, long 8.7.
- **World.** 70 × 70 m, walled; 25 boulders, 2 walls with an opening, 8 pits (fall in = die); 40 food items that regrow; corpses become food.
- **Generation.** 30 spiders, 90 s. Fitness = seconds alive + 0.5 × energy gained. The top 3 are kept, and 27 children are made by block crossover of two of them plus mutation.
- **Runs.** `SEED={1,2,3} PLAST=1` and `SEED=1 PLAST=0`, `GENS=1500`, cloud CPU, about 13 s per generation. A first launch without body genes was stopped at gen 40; its files are suffixed `_v1nobody`.
- Results: `walk/results/arena/arena_legs_p{0,1}_<seed>.jsonl`, one line per generation. GIFs: `arena/results/*.gif`.

**Final, 1500 generations each. Means over the last 100 generations; gate weights and bodies are for the top 3 of each generation.** One cloud restart at about gen 1300–1500; the runs resumed from their per-generation checkpoints. The resumed generations re-run with the same seeds, and the jsonl keeps the last line per generation.

| run | main skill (gate weight) | kills / gen | food / gen | mean life | top-3 score |
|---|---|---|---|---|---|
| seed 1, learning | hunt 0.84 | 21.0 | 28 | 12.3 s | 443 |
| seed 2, learning | hunt 0.91 | 23.0 | 26 | 14.0 s | 434 |
| seed 3, learning | hunt 0.77 | 23.2 | 25 | 11.1 s | 470 |
| seed 1, no lifetime learning | food 0.92 | 10.6 | 303 | 35.4 s | 693 |

Figure: `results/arena/arena_history.png` (copied to `arena/results/`).

- **All 3 learning runs ended as cannibal societies; the control stayed a society of foragers that bite opportunistically.**
  - Takeover times: seed 1 about gen 300, seed 2 about gen 200, seed 3 about gen 450.
  - Seed 3 first had a cannibal phase at gens 200–300, then foraged until about gen 450.
  - In seed 3's cannibal phase from about gen 450 to 1300, the top spiders hunted **by ear** (listen 0.47–0.72, hunt under 0.05). They switched to hunting by sight (hunt 0.79) only after about gen 1300. Two different routes to the same predator.
  - The control had 1 run only. Whether lifetime learning causes the cannibal takeover cannot be told from 3 vs 1 runs, because the takeover is a single event per run. Needed: more control seeds, and learning runs with eta frozen at 0 from mid-run.
- **Cannibal societies score about 35% lower** (434–470 vs 693 for the top 3) and spiders live a third as long. Selection is relative within one arena, so a hunter beats its arena-mates even when the whole arena does worse.
- **Lifetime learning was switched off by evolution.** Median eta went from 0.05 to 0.000–0.003 in all 3 learning runs (most of the fall by gen 500). With this reward (energy change) and this learner (node perturbation on the gate's output layer), learning during a 10–90 s life did not pay. A longer life or a denser reward may change that.
- **Bodies:**
  - **Size** went to the cap (1.65) in all 4 runs. **Body length** also went to the cap (3.96 m) in 3 of 4 runs; seed 3 ended at 3.64 m.
  - **Leg lengths** ended at the extremes (0.61–0.71 or 1.52–1.65 m), never in between, and the pattern differs by run:
    - seed 1: long, short, long, short (front to back);
    - seed 2: short, long, long, long;
    - seed 3: long, long, long, short;
    - control: short, long, short, long.
  - So the extremes are robust; the order is not. Width went to the minimum (0.36–0.39) in 3 runs and to the maximum (0.99) in seed 3.
  - The size cost is too weak: the caps bind. Next time, size should also cost speed or turning.
- **Biting is on whenever alive** in every run (bite seconds ≈ seconds alive). The bite cost (3/s) is too low to matter. Pits kill 5–11 per generation in every run; no run learned to avoid them well.
- GIFs (`arena/results/`):
  - generation 0: `arena_legs_p1_1_g0.gif`;
  - first cannibals: `arena_legs_p1_3_g200.gif`;
  - hunters vs foragers at about gen 500: `arena_legs_p1_1_g550.gif`, `arena_legs_p0_1_g500.gif`;
  - final: `arena_legs_p1_2_g1499.gif`, `arena_legs_p0_1_g1499.gif`.
- Next, if wanted:
  - more seeds of the control (and of learning with eta frozen) to test the learning ↔ cannibalism link;
  - a size cost on speed;
  - a real bite cost;
  - fitness measured against a fixed reference population, so restraint can pay.

## 2026-12-03 ~05:30–08:00 UTC: scenario arenas with cross-pollination (owner 05:05: "arenas with different interesting scenarios, mazes, two sided worlds with narrow bridges, etc. Cross pollinate high scoring individuals")

- **Code.** The arena commit was re-applied on top of `combine/project-milli-vibe` at 343be38, the latest; local branch `arena2`.
  - `walk/arena.py`:
    - `make_world(rng, scen)` with 4 scenarios (see docstring);
    - island mode (`SCEN`, `ISLANDS`, `MIG`);
    - a neighbour cache for boulders and antennae. It made the run about 2× faster; results are bit-identical, checked on the open and maze worlds with the same seed.
  - `walk/arena_cross.py`: tests every final population in every world.
  - `arena_plot.py islands`: the island figure.
- **Scenarios:**
  - **open:** the first arena.
  - **forest:** 80 boulders of 0.5–1.4 m and 4 pits.
  - **maze:** 7 × 7 rooms of 10 m with walls of boulders. Doorways are 4 m wide. The maze is perfect (depth-first) plus 15% extra doorways, and has 4 small pits.
  - **bridges:** a chasm of pits (radius 3 m) down the middle, with 2 bridges 2 m wide at their narrowest. Spiders start on both sides; 75% of the food grows on one side, chosen per generation.
- **Cross-pollination.** One process per world. Every 25 generations each world posts its top 3; the others wait for all posts. The next population in each world is:
  - the local top 3;
  - the best spider from each other world (3);
  - 24 children of one local parent and one parent drawn from the local top 3 plus all 9 migrants.
  - Other rules are as in the first arena, with lifetime learning on and fresh starting spiders.
- **Run.** `SCEN={open,forest,maze,bridges} ISLANDS=open,forest,maze,bridges MIG=25 SEED=1 TAG=_x GENS=1000`, cloud CPU, about 10 s per generation. **1 run (1 seed).**
- Results:
  - per generation: `walk/results/arena/isl_<scen>_p1_1_x.jsonl` (migration events are separate lines);
  - figure: `results/arena/islands/islands_history.png`;
  - GIFs: `results/arena/islands/` (previews, g200, g999). All copied to `arena/` here.

**Over the run (top 3, block means of generations 750–999):**

| world | main skills | kills/gen | food/gen | pit deaths | starved | top-3 score |
|---|---|---|---|---|---|---|
| open | food 0.88 | 11 | 418 | 13.5 | 2.3 | 913 |
| forest | food 0.93 | 15 | 515 | 7.9 | 2.4 | 1049 |
| maze | food 0.52, avoid 0.36, hug 0.06 | 13 | 191 | 3.3 | 9.7 | 495 |
| bridges | food 0.96 | 12 | 423 | 14.3 | 1.8 | 1000 |

**Cross test (`arena_cross.py 1_x 999 5`).** Each world's final 30 spiders were run alone in 5 fresh worlds of each kind (seeds 900000–900004). Mean fitness per spider; rows are the source world, columns the test world:

| from \ in | open | forest | maze | bridges |
|---|---|---|---|---|
| open | **379** | **439** | 125 | 347 |
| forest | 323 | 380 | 140 | 305 |
| maze | 339 | 428 | **169** | 342 |
| bridges | 355 | 436 | 149 | **368** |

- **No cannibal takeover in any of the 4 worlds over 1000 generations.** Kills stayed at 10–15 per generation and food-seeking dominated. In the first arena (no migration), all 3 learning runs went cannibal by gen 200–450. Possible reasons:
  - migration keeps bringing in food-seekers;
  - harder worlds favour foraging;
  - chance (this is 1 run).
  - A no-migration control of the same 4 worlds would separate these.
- **The maze makes its own strategy:** obstacle avoidance and wall-hugging (avoid + hug 0.3–0.7 of the gate). Maze spiders are the best in the maze (169 vs 125–149), and still close to the best elsewhere. They are the most general population; forest spiders are the least.
- **Outside the maze, the populations are nearly interchangeable** (within about 15% in each column). Migration every 25 generations seems to keep the gene pools mixed, so there is little specialisation except in the maze.
- **Nobody learned to cross the bridges:** 0.4–1.2 crossings per 30 spiders per world, whatever the source world. The chasm kills about 14 per generation all run long. Fitness is relative within the arena, so staying on your own side is not punished.
- **Lifetime learning went to near zero again** (median eta about 0.001 by the end). In maze and forest it rose to 0.03–0.06 mid-run (gens 450–620) before falling back.
- **Bodies:** maximum size again, long bodies (3.5–3.9 m), most legs long.
- Next, if wanted:
  - a no-migration control on the same 4 worlds;
  - a bridges world where all food is on the far side at the start, so crossing is required;
  - fitness against a fixed reference population, to break the relative-fitness traps.

## 2026-12-03 ~08:00–12:40 UTC: sweep arena, moving walls force a bridge crossing (owner: "flee a moving wall or something like that, to force crossing the bridge"; then "they should be pushed, not killed", "make the death by starvation a bit longer", "the wall should trigger fear like a predator", "inject more bridges, some a bit wider and make the gap a bit longer in some parts", "scramble the arena every time with the wall coming from a different direction")

- **World `SCEN=sweep`** (`walk/arena.py`, `make_world`, `sweep_fronts`):
  - a chasm of pits across the middle with 4 bridges, widths U(2, 4.5) m, at random heights at least 10 m apart; the pit segments have radii U(3, 5) m, so the gap is longer in some places;
  - spiders start on one side (canonical x < −6);
  - wall 1 sweeps from that edge to x = −3.5 between 10 and 40 s, holds until 50 s, then goes back by 60 s; wall 2 sweeps from the far edge to x = +3.5 between 50 and 80 s. So a spider must cross, then cross back;
  - walls **push** (bodies are clipped to the free strip; `pushed_s` logs the seconds pushed). They do not kill; pits do;
  - the wall counts as danger for the flee skill and the danger eyes. A fear trace (nearness max(0, 1 − d/15), fading over 3 s) feeds the gate. **This fear trace is now on in every world, which changes the other scenarios slightly;**
  - in the sweep world bites do 0.25× damage (`SWEEP_BITE`) and energy drain is 0.5× (`SWEEP_DRAIN`, the "starvation a bit longer" request);
  - fitness (`FITW=survive`) = seconds alive + 0.1 × energy gained + 60 if alive at 90 s;
  - **v5, direction scramble:** each generation the whole world is rotated by a random multiple of 90° and mirrored at random (`Rw`, saved in `stats['R']`). Note: the spiders have no compass, since all senses are body-relative. So this removes layout regularity, not a compass bias.
- **Earlier versions were stopped and their files kept with suffixes:**
  - `_v1fit`: default fitness → cannibal massacre at the start;
  - `_v2kill`: walls killed;
  - `_v3push`: walls push;
  - `_v4fixed`: more bridges, before the scramble.
  - All are in `runs/arena`, `results/arena` and `results/arena/logs`.
  - **Also changed:** the bridges world is now built by the same segment code (29 pits instead of 24), so the bridges scenario differs a little from the island run.
- **Run.** `SCEN=sweep SEED={1,2,3} GENS=1000`, plus `SEED=4 TAG=_frombridges INIT=runs/arena/isl_bridges_p1_1_x_g999.npz`. No islands, 30 spiders, 90 s, lifetime learning on, cloud CPU at 7–9 s per generation. The cloud container restarted several times; runs resumed from `_last.npz` (a watchdog restarts dead runs). **4 runs.**
- **Evaluation:** `sweep_eval.py <run> 3` runs every 50-generation checkpoint in 3 fresh scrambled worlds (seeds 950000–950002) and reports shares of the 30 spiders. "Crossed" means reached x > 3.5 alive; "back" means returned to x < −3.5 after crossing. Output: `results/arena/islands/sweep_eval_<run>.json`.
  - **Fixed:** an `A = ...` line in `sweep_eval.py` had been commented out by mistake, and old suffixed checkpoints matched the glob.

| run | crossed g0 → g500 → g750–999 | alive at 45 s (g750–999) | back | alive at 88 s | main cause of death | top-3 gate (g750–999) |
|---|---|---|---|---|---|---|
| seed 1 | 0.16 → 0.18 → **0.17–0.43** (mean 0.27) | 0.13–0.33 | 0.01–0.10 | 0.00–0.07 | pit 0.8–0.9 | food 0.56, avoid 0.29, flee 0.08 |
| seed 2 | 0.13 → 0.00 → 0.00–0.03 | ≤0.01 | 0 | 0 | eaten 0.7–0.8 | hunt 0.92 |
| seed 3 | 0.11 → 0.00 → 0.00–0.01 | ≤0.01 | 0 | 0 | eaten 0.7–0.8 | hunt 0.76, listen 0.21 |
| from bridges | 0.20 → 0.16 → 0.08–0.14 | 0.04–0.13 | 0–0.02 | 0–0.03 | pit 0.6–0.9 | food 0.90 |

- **Only seed 1 learned to cross (1 of 4 runs).** From about generation 550 it crosses 2–3× more often than at the start, and some spiders cross back before wall 2. In training (g750–999) 2.7 of 30 survive both walls per generation; the others manage 0.1–0.8.
- **2 of 4 runs became hunter societies** (hunt 0.76–0.92 of the gate), even with bites at 0.25× damage. About 23 of 30 are eaten per generation, mostly before wall 1 arrives. With survive-fitness, eating a neighbour early still pays: energy, and fewer rivals in the gate area?
- **Bridge champions stayed foragers** (food 0.9) and kept falling into the chasm. Pre-training on the static bridges world did not help.
- **Bodies:** size at the cap in all runs. Body length 3.96 m (the cap) in the three runs that failed; **seed 1 has short bodies (1.46 m)**. Perhaps short bodies turn better on narrow bridges (1 run, untested).
- Lifetime learning: median eta 0.000–0.03 by the end (near zero again).
- GIFs (`results/arena/islands/`, copied to `arena/results/islands/`): `preview_sweep_v5_11.gif`, `preview_sweep_v5_12.gif`, `sweep_v5_s{1,2,4}_g200.gif`, `sweep_v5_s1_g999.gif`, `sweep_v5_s4_g999.gif`.
- Possible next steps:
  - more seeds;
  - make the chasm edges visible to a sense (pits are currently seen only as danger nearby);
  - reward crossing directly;
  - test whether short bodies cross better.

## 2026-12-03 ~10:05–14:10 UTC: no-migration control of the scenario arenas (owner 10:03: "Run the experiment")

- **Question:** in the island run (entry above, 1 seed) no world went cannibal, while all 3 learning runs of the first arena did. Was it the migration?
- **Run.** `SCEN={open,forest,maze,bridges} SEED=1 TAG=_nomig GENS=1000`, with no `ISLANDS`, so each world evolves alone. Otherwise as in the island run (30 spiders, 90 s, lifetime learning on).
  - Logs: `results/arena/{arena_legs_p1_1_nomig,isl_<scen>_p1_1_nomig}.jsonl`.
  - Comparison: `nomig_compare.py` → `results/arena/islands/nomig_compare.json`.
  - **1 seed per world.** All 4 finished 1000 generations before the owner's stop at 14:09.
  - Caveat: the code changed in between (fear trace in every world; the bridges chasm is built by the sweep segment code), so this is not an exact replay.
- **Result: no cannibal takeover without migration either.** The top-3 gate weight on hunt stayed at 0.00–0.04 in all 4 worlds and all 250-generation blocks. Food-seeking skills (food + forage + smell) were 0.65–1.00.

| world | kills/gen g750–999, islands vs alone | food/gen, islands vs alone | forage weight, islands vs alone |
|---|---|---|---|
| open | 11.2 vs 11.2 | 418 vs 378 | 0.97 vs 0.98 |
| forest | 14.6 vs 15.0 | 515 vs 453 | 0.99 vs 1.00 |
| maze | 12.9 vs 11.3 | 191 vs 113 | 0.57 vs 0.97 |
| bridges | 11.5 vs 8.4 | 423 vs 566 | 0.99 vs 0.65 |

- **So migration is not needed to prevent the takeover.** In the first arena, hunt passed 0.5 at generations 294, 218 and 177 (`arena_legs_p1_{1,2,3}`). The control open world (same scenario) never got there in 1000 generations.
  - Differences from the first arena: the new fear trace; the island-era code (more food? check `make_world`); and chance (1 seed vs 3).
  - The fear trace is the most likely cause to test next: `open` with fear off, several seeds.
- **Note the sweep world (entry above):** with the same code, 2 of 4 sweep runs did go hunter. So cannibalism still evolves when a crowded start makes neighbours the easiest food.
- **Maze alone** dropped the avoid and hug strategy the island maze had: forage 0.97 vs 0.57, and food fell to 113 per generation, with more starving (about 15 per generation). The island maze's avoid and hug mix may have come from migrants or from chance.
- Stopped by the owner at 14:09 UTC (all runs had finished). Next was to have been the fear-off control.
