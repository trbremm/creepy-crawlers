## 2026-12-13 22:19 — Procedural bodies from the genome: what a typed port must carry (prediction)


Owner 22:16, `RESEARCH: A procedural creature model for rendering to be coupled to the compiler to give them bodies for the nervous system to couple to`. Signed claude:ntibv3. Research manager, coordinator and treasurer are the same agent here (no subagents); the judgments below are one agent's.

**Reading.** Today a creature's body is hand code per creature (`water.fish()`, `new Crawler(14, 0.95)`) and a hand renderer per page, while its brain is designed from a body card. The card says what the body senses and does but holds no geometry, and it carries "numbers no rule derives" (fish: `wave_amp` 0.4, `steer_gain` 0.12), tuned by hand around the one hand body. I read the request as: grow the body from the same description the brain comes from, so the two match by construction, with the senses and muscles exposed as typed ports and one renderer for every creature.

**Lookup.** `body card`, `genome`, `steer gain body`, `ports`. Reused: the body card and its ports (autobrain, L110: every port says code, sign, range); the water solver and the shelf fish brain as ported to JS (`water/web/water.js`: clock ring `wave_invert`, wave chain `wave_body_avg_s2`, cord `relay_avg_s3`, seer `bearing_s<i>` + `steer_s<i>`; nothing schooled here); `Crawler` for walkers; the pyrography kit. L162 and L144 (a body should measure what it can about itself; typed costs were wrong, measured ones right) suggest the probe arm. L12 (proportions, not size, make the hard body) suggests the body family must vary proportions. L07 (a chain compounds) warns that the cord at 20+ joints is outside what the relay was checked at; I record the cord's steer at the tail. Codex's five bodies (`volumes/BODY_PORTS.md`, log 19:18) fix ports by hand per profile and grow the brain; this line grows the body and keeps the brain. Mismatch: the compiled fish board (PR 357, open) has no browser kernel yet (compiler thread, item 2), so the brain here is the same shelf parts assembled by `water.js`, built at the body's joint count. Stated on the page.

**Build.** `bodygen/`: a shape block next to the card (head, spine pieces, piece length, tail fin, limbs per segment) -> a plan: pieces, joints, sensor mounts, and the port list with each element's place on the body. Adapters make the water body or the walker from the plan; one renderer draws any plan. Check 0: the plan grown from the fish and pillbug shapes equals the hand bodies number for number.

**Question (what a typed port must carry).** The port type today is code, size, range and a sign in words. Is that enough for a brain to meet a body it was not tuned around? Two rival answers: (a) yes, the eye-to-steer loop is closed and saturating, so a wrong gain mostly corrects itself; (b) no, the port also needs its *effect* (how much the body turns per unit of steer), and only the grown body can say that, by trying itself at birth.

**Experiment.** 24 fish bodies drawn from the shape space (pieces 6 to 24, piece length 0.15 to 0.4 m, tail fin 1 to 5, head 0.3 to 0.9 m; seeded) plus the hand fish (12 pieces). The brain is built from the same genome (chains as long as the spine), 3 part mixes. A day is 60 s, 10 food, fresh worlds 5000+ (8 per body and mix). Arms differ only in the steer gain (wave amplitude stays 0.4):
1. *typed*: 0.12 from the card.
2. *rule*: 0.12 x 12 / pieces (same total bend; a designer rule from the shape, no measurement).
3. *measured turn rate*: birth probe (no food: swim 10 s with steer held at +1, then -1, outside observer reads the path), gain set so one unit of steer turns the body as fast (rad/s) as it turns the hand fish.
4. *measured curvature*: same probe, gain set so one unit bends the path as much (rad per metre) as the hand fish's.
5. *shuffled* (control): arm 4's gain taken from another body.
6. *tuned* (ceiling): best of 8 gains by food on separate worlds 7000+ (4 per gain, mix 1).
Sign mutant: the same 25 bodies grown with the joint axis mirrored (positive bend turns left). Typed and probe arms again; the probe also reads the sign.

**Predictions.**
0. Grown fish and pillbug equal the hand bodies exactly; the grown fish eats what the hand fish eats, to the fish.
1. Typed loses at least 20% of the tuned ceiling's food over the family, mostly on bodies of 16+ pieces (too much turn: the path coils) and on 6 pieces.
2. The rule recovers more than half of that loss but not all (it ignores length, fin and head).
3. Measured curvature is within 10% of the ceiling and beats measured turn rate (my guess: homing on a 1.5 m bite is geometry, not timing). Rival: turn rate wins because the cord's delay is in ticks.
4. Shuffled is no better than typed.
5. Mirrored bodies: typed eats under a third of its normal food (it steers away), the probe arms eat as on normal bodies (within 5%).
6. Port check: a brain built for 12 joints is refused on every body with another joint count before it runs (trivial, counted).

**What would change my mind.** Typed within 5% of tuned across the family: then answer (a) holds, code/sign/range is a sufficient type for this loop, and the body's numbers on the card matter less than L02 suggests. Shuffled as good as measured: then any gain in a wide band works and the probe is idle.

**Evidence type.** Live body in simulation (movement changes the next sensation), drag-only water, hand glue at the joints, frozen shelf parts. The probe's reading comes from an outside observer: the fish has no sense of its own turning (the card has no flow sense), which is itself a finding to state.

**Budget (treasurer).** One pass: generator + checks, one experiment (about 5,000 simulated days, minutes of CPU), one toy page. Stop after the comparison and the page; pillbug variants and the compiled board in the browser are named as next, not done. Prior art as pointers: morphological computation (Pfeifer), motor babbling / body schema, Sims' evolved creatures (body and brain from one genotype).
