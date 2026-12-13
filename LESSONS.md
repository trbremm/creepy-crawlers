# Lessons: what the project already learned, one line each

Read the topic you are about to work in **before** you design a school, wire a board, tune gains or submit a lead. Faster: `python lookup.py <words>` searches these lessons together with the shelf, the datasheets, SCHOOLS.md, the pool and the log. `log/new.py` and `debt/pool.py submit` print the closest lessons for the title you give them.

Each lesson is a rule someone paid for, with the evidence that taught it. The [log](log/) is the archive; this file is the index of what the log taught. [SCHOOLS.md](SCHOOLS.md) has the long worked examples; [PARTS.md](PARTS.md) the datasheets.

**Keeping it short** (checked by `python lookup.py --check` in CI):
- One line per lesson: `- **Lnn** What is true. **Do:** what to do about it. ([evidence](path))`. Under 420 characters; the evidence holds the detail.
- At most 80 active lessons. To add one past the cap, merge two or retire one.
- Add a lesson in the same PR as the result that taught it, when it would change someone else's next decision. A lesson that only matters to one experiment stays in the log. `python lookup.py --harvest` lists recent log lines that sound like lessons.
- Ids are never reused. When a lesson is wrong or superseded, move its line under **Retired** with `→ Lnn` or `wrong:` and the evidence; never delete it silently.
- In a prediction entry or PR, name the lessons and shelf parts you used, or the mismatch that ruled one out ("L03 checked: adder fed at scale 2").

## Reuse and assembly

- **L01** A part that wins alone can still lose inside the creature: the creature was limited by another part. **Do:** find the limiting part with a per-part control first, then swap on fresh worlds and judge in the live body. ([fish wave swap](log/2026-12-09/1129-integration-audit-which-creature-uses-which.md), [SCHOOLS failures](SCHOOLS.md#failures-that-teach-keep-them-in-mind))
- **L02** A board's gains are tuned around one part's quirks. **Do:** re-school the gains with the new part in the loop before judging a swap (field adders in the biped: ½x fixed, 1x worse until re-schooled). ([SCHOOLS failures](SCHOOLS.md#failures-that-teach-keep-them-in-mind), [growth with adders](log/2026-12-13/0137-a-school-across-growth-with-adders-in-the-loop.md))
- **L03** Shelf parts fail far below their schooled input range: the adders ran cold (inputs 5-25x too small), so their floor error dominated. **Do:** read the schooled range off the datasheet, match it at the port, run `python -m volumes.ranges`. ([verified](log/2026-12-13/0339-verified-the-shelf-adders-ran-cold-they-did-not.md), [range audit](log/2026-12-13/0944-range-check-on-the-live-code-path-densities.md))
- **L04** A field part's error floor belongs to its placement draw, not only its checkpoint: the same adder floors on most draws at ½x-1x and few at 2x-3x. **Do:** test several draws and densities, not the one shipped export. ([draws](log/2026-12-13/0944-range-check-on-the-live-code-path-densities.md))
- **L05** Parts are schooled on one upstream checkpoint (every shelf medulla on lamina glam_s2), and tests have loaded the wrong one silently. **Do:** load upstream parts by the name recorded in the part's JSON and assert it in the test. ([wrong lamina](log/2026-12-13/0450-check-which-lamina-feeds-the-local-medulla-tests.md))
- **L06** A relay-warm-started cell cannot flip a sign; a straight join failed 3/3 where a half-turn input join worked. **Do:** supply sign changes by geometry (`port.turn 'half'`, a seam), and make every stepper apply the same turn. ([efference copy](log/2026-12-12/2021-fly-vision-ladder-efference-copy-results.md), [mirror seams](SCHOOLS.md#testing-a-mirror-seam))
- **L07** Cells schooled alone can compound down a chain (gain above 1 coils a 16-joint body). **Do:** school a part that will be chained as a chain, and test it at the chain length it will run. ([SCHOOLS 15](SCHOOLS.md#15-follow-a-control-told-us-which-skill-and-the-bar-had-to-be-the-chain))
- **L08** One shelf part per board join adds a tick of lag; a chain at 1 tick per join was too slow for a steering loop. **Do:** count the loop's lag budget and run fast chains in sub-ticks. ([SCHOOLS failures](SCHOOLS.md#failures-that-teach-keep-them-in-mind))
- **L09** Exact-rule controls inside the board show which skill is missing before any school is run (exact leak 17.2 vs exact delay 13.7 food). **Do:** put the ideal version of each candidate job in the board first. ([SCHOOLS 15](SCHOOLS.md#15-follow-a-control-told-us-which-skill-and-the-bar-had-to-be-the-chain))
- **L10** When an experiment surprises you, the next job is often already on the shelf or is a smaller operation another creature needs. **Do:** run `python lookup.py` on the operation, not the creature, before another tuning pass. ([SCHOOLS](SCHOOLS.md#when-the-question-changes))

## Schools and curricula

- **L11** Hardest-first carries when the hard case scales the same dynamics (body), not across a sampling threshold (tap ear). **Do:** school the hardest of each kind of difficulty. ([toddler](log/2026-12-12/2108-toddler-schooled-support-carries-to-the-adult.md), [ear](log/2026-12-12/2135-bolt-tap-ear-schooled-on-the-hardest-ear-first.md), [roll](log/2026-12-13/0122-bolt-rolling-body-does-hardest-first-carry-for.md))
- **L12** For a body, proportions not size make the hard case: the toddler (big head) failed with body-unit gains that held the adult. **Do:** scale gains by each joint's own load and find the hard body by trial. ([growth](log/2026-12-12/2048-standing-across-growth-needs-gains-set-by-each.md))
- **L13** Small leaky cells make one smooth monotone kink; window, latch-with-reset and pulse-stretcher cells failed (0/9, 0/3, 0/12). **Do:** split a two-kink job into one-kink parts (two compare copies into a ring bit) or build it by operation. ([event cell](log/2026-12-13/0130-event-cell-school-a-pulse-stretcher-for-brief.md), [stretcher](log/2026-12-13/0231-event-stretcher-and-meal-burst-from-shelf-parts.md))
- **L14** tanh cells cannot make a product (flat multiplier 0/3, override as product 0/1, two-layer delay+compare medulla 0/6). **Do:** use a twist or a sum form; treat any compare-by-product as the risky step. ([SCHOOLS 4](SCHOOLS.md#4-multiplier-a-twist-plus-a-tiny-map-flat-cell-failed), [two-layer medulla](log/2026-12-13/0900-vision-ladder-rung-5e-a-two-layer-medulla-delay.md))
- **L15** No ring school has learned to pick one of several equal peaks (GAP, CHOOSE 0/8; chooser ring picks only while running hot). **Do:** do not re-run a choosing school without a new ingredient (inhibition that cools the ring, choose by body). ([SCHOOLS 16](SCHOOLS.md#16-gap-and-choose-picking-one-of-several-equals-is-not-learned-yet))
- **L16** Varied density from step 1 is too hard for some parts (medulla 0/7); a curriculum fixes it. **Do:** start at 1x and widen the density mix. ([SCHOOLS failures](SCHOOLS.md#failures-that-teach-keep-them-in-mind))
- **L17** Judge an ES fine-tune in the world the part will live in: the fin passed its course judge and lost in the pond. **Do:** score ES on the live world with the real senses and lags. ([field fin](log/2026-12-09/1352-field-fin-cell-results.md))
- **L18** Wiring gains are often already best; a 5x5 grid showed the fly's hand gains could not be beaten. **Do:** grid first, ES second. ([SCHOOLS failures](SCHOOLS.md#failures-that-teach-keep-them-in-mind))
- **L19** The seed picks the solution: 3 of 9 twist-tree seeds fall into one failing family visible by step 1,000. **Do:** screen seeds early and report failures by family. ([SCHOOLS 9](SCHOOLS.md#9-twist-tree-screen-the-seed))
- **L20** Check the information limit before tuning: the first hard end of the tap ladder was past it, and velocity noise above ~0.02 m/s blocks the settle rule. **Do:** show an oracle can do the task at the hard end before schooling there. ([tap ear](log/2026-12-12/2135-bolt-tap-ear-schooled-on-the-hardest-ear-first.md))
- **L21** A raw sense that is nearly flat over the range that matters cannot be schooled into a reflex (loom on raw brightness 0/3). **Do:** adapt and amplify the sense first. ([SCHOOLS failures](SCHOOLS.md#failures-that-teach-keep-them-in-mind))
- **L22** DAgger rounds never helped the leg schools; growing generations from a parent field part did. **Do:** keep round 0 and grow from the best parent (`INIT=`). ([leg schools](log/2026-12-13/0301-leg-that-holds-off-1x-results-of-mixed-density.md))
- **L23** Practice must cover the real move and both sides: a practice that ended at the first fall left one foot's sense biased (seed 2's misses). **Do:** practise slowly, let the body get up and go on, and check each side's data. ([practice falls](log/2026-12-13/0656-practice-falls-cut-the-sense-short-let-the.md), [seed 2](log/2026-12-13/0525-seed-2-s-dips-are-the-school-drifting-not-the.md))

## Density

- **L24** Volumes must average, not sum: a summing part works only at its trained density and point places. **Do:** density-averaged links (`DenseStrip(norm=True)`) and a mixed-density school for every new part. ([CLAUDE.md finding 11](CLAUDE.md#working-agreement-density-averaged-links-owner-2026-12-08-averaging-should-be-a-rule))
- **L25** 16-point parts lose their unique points at ½x; even port rings plus field parts hold it. **Do:** prefer a field part (`library/fieldpart.py`) when a 16-point part fails ½x. ([field parts](log/2026-12-09/1102-field-parts-parts-as-continuous-fields-and-even.md))
- **L26** The field leg's ½x loss sits inside the leg's own slices, not its connections, and starts anywhere below 1x (¾x = ½x). **Do:** fix the part's interior, not the port. ([density curve](log/2026-12-13/0342-field-leg-density-curve-the-loss-starts-below-1x.md), [debt item](debt/research/2026-12-13-field-leg-still-fails-at-half-density.md))
- **L27** A whole creature can starve on any jittered cloud, even at 1x, while each part passes alone. **Do:** test the creature on jittered clouds at ½x-3x, not only the exact 1x sample. ([reference bug](log/2026-12-13/0132-reference-bug-retrofit-results.md))
- **L28** Heads on a closed two-way ring die at ½x, and it is not a gain problem. **Do:** read the debt item before another gain sweep on ring heads. ([dial heads](debt/research/2026-12-12-dial-heads-die-at-half-density.md))

## Senses

- **L29** Motion detectors report temporal frequency: the same turn reads ±70% across textures, and lateness, not loudness, caps steadying. **Do:** fix the loop's lag before cleaning the eye. ([constancy](log/2026-12-12/2240-vision-ladder-rung-2c-speed-constancy-by-a.md), [cleaner eye](log/2026-12-12/2235-vision-ladder-a-cleaner-eye-does-not-steady-the.md))
- **L30** A lamina that reports one-tick change drops local direction; a band-pass lamina restores part of it. **Do:** check what the upstream code keeps before schooling the next layer harder. ([band-pass](log/2026-12-13/0420-does-the-band-pass-lamina-still-dip-at-double.md))
- **L31** Direction can live in movement, not in the sensor: BOLT's "listen twice" side came from listening after moving, not from prealignment. **Do:** run the ablation that removes the claimed cause. ([listen twice](log/2026-12-13/0221-listen-twice-verified-on-the-tap-twin-the.md))
- **L32** A body feels where its weight is from sole pressure, but not how fast it moves (pressure velocity and head acceleration failed in the loop). **Do:** keep velocity a named scaffold until a cue carries it. ([body sense](log/2026-12-13/0126-the-toddler-balances-on-a-body-sense-learned.md))

## Evidence and verification

- **L33** Single-seed and two-machine results have misled us. **Do:** 3 seeds per learned arm, count early failures, and name which cases selected the model and which tested it. ([CLAUDE.md](CLAUDE.md#working-agreement-lab-notebook), [n = 2](log/2026-12-12/2106-toy-bot-commit-broke-the-compiler-fly-replay.md))
- **L34** Submitters have ticked pool boxes their evidence does not meet (seeds, fresh worlds on a one-start result). **Do:** tick only what the Claim's numbers show; verifiers check every ticked box against the evidence, not the tick. ([second lamp lead](debt/pool/2026-12-13-a-second-lamp-can-take-over-pursuit-by.md), [pool](debt/pool/README.md#criteria))
- **L35** An offline test fed the wrong inputs gave a confident wrong diagnosis (adders tested at the already-too-small live scale). **Do:** record the live input statistics and replay them before explaining a failure. ([adders](log/2026-12-13/0339-verified-the-shelf-adders-ran-cold-they-did-not.md))
- **L36** When a result looks too good, look for a leak: the rival gets the same information, state resets between trials, the readout does no hidden work. ([AGENTS.md](AGENTS.md#research-working-agreements))
- **L37** Mirrored sides give identical results, so two sides per world only double the count. **Do:** one side per world in schools, and report per side when misses are one-sided. ([seed 2](log/2026-12-13/0525-seed-2-s-dips-are-the-school-drifting-not-the.md))

## Compiler, CI and tooling

- **L38** Exports are not bit-reproducible across machines or torch builds (float32 moves ~1e-6), which broke the 1e-10 fly replay. **Do:** pin exports to the checkpoint's SHA and never regenerate them in CI. ([toy bot](log/2026-12-12/2106-toy-bot-commit-broke-the-compiler-fly-replay.md))
- **L39** A Windows CRLF checkout made five generated boards look stale. **Do:** check line endings before rebuilding generated files. ([CRLF](log/2026-12-13/0321-bolt-split-replay-and-frozen-fly-recheck.md))
- **L40** Changing `library/fieldpart.py` changes the fly toy's board hash. **Do:** rerun `python -m volumes.toys build` and commit the bundle in the same PR; after adding parts, `python -m volumes.shelves --build`. ([toys pipeline](volumes/TOYS.md))
- **L41** `main` moves fast and refuses a PR that is behind it. **Do:** merge `main` in (or `update-branch`), wait for the five checks, merge at once. ([merge gate](AGENTS.md#merge-gate-on-main-owner-2026-12-12))

## Retired

(none yet)
