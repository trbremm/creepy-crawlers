# Parts list (datasheets)

Started 2026-12-07 (owner: "Agreed", to keeping a one-line datasheet per part, after the sphere results). The goal is to design a brain
the way one designs a circuit board: parts with a known job, joined at standard interfaces. Each entry says what the part takes in, what
it gives out, where it is exact, and how many seeds that rests on. Numbers come from the log (`log/<day>/` from 2026-12-08, `log/<day>.md` earlier) and
REVIEW.md; the date in brackets is the entry to read. What comes next is in `ROADMAP.md`. A part is **ready** when it is exact at its trained size in every seed.

**Two kinds of entry:**
- **Shape:** the geometry does the job, checked by hand with no training.
- **Trained:** a volume learned the job.

The sphere showed that these can differ a lot.

## Standards (interfaces)

| Interface | Form | Meaning | Status |
|---|---|---|---|
| **Labelled port** (`ribbon/board.py`, LABEL=1) | two frozen slices of the reference wrap adder fed a = 1, b = 0; a one-bit chain signal, two active states | fixed by an extra loss: the port read-out must say "NOT chain bit" with the reference's answer weights | works: all 5 parts that learned with it share the convention; random boards ≥ .9 exact in 40/40 (16 bits), 40/40 (32), 39/40 (64). Costs: 2 of 6 parts failed to learn with the extra loss (seed 1 only). (12-07 15:08) |
| **Unlabelled port** (same, LABEL=0) | two states | not fixed: parts split 4 / 5 into two opposite conventions | joins only within a convention (40/40 inside a family, 0 across). Superseded by the labelled port. (12-07 14:52) |
| **Phase code** (`ribbon/tree/twisttree.py`, PHASE=1) | every node's K activities are +P (on) or −P (off), P shared | the sign | adopted (match .91–.99), keeps "off" from fading; on plain OR trees, every node right .94 at 128 inputs in 3/3. With the mirror-paired motif it becomes dual rail (partner points carry opposite phase). Not yet shown at a join between two parts. (12-07 19:53; 12-07 21:57) |
| **Follows its input** (requirement, not a format) | any part that is joined to others | one resting state per input, whatever came before; checked by a late-input test or a worst-start test | found twice on 12-07: parts latch on their first input and break joins (composition thread, branch `claude/project-thread-pr6u79`, cured by `track` training); trees remember their start (cured by `UNIQ=1`, log/2026-12-07 21:16) |
| **Limb port** (`bug/leg.py`, LOG 12-08 07:30) | per tick, body → limb: wave y and steer s at its segment, own swing angle / AMAX, own lift 2h − 1; limb → body: swing and lift speed, all in [−1, 1] | right limbs are the reflected part | used by the bug (3 seeds, 3–8 segments) |
| **Touch-spot port** (`walk/tentport.py`, tentacle) | one slot per segment, 2 numbers: a smooth spot exp(−(Δz/0.1 m)²/2) at the touch, and side × spot; zeros = no touch. Set in metres, so one convention for 8–24 segments | where along the arm (the spot) and which side (the sign) | works: the touch school writes it (peak within 10 cm 91–96%, side 97–100%, 3 seeds × 2 schools); any of 3 senders × any of 3 bend receivers holds 51–53 / 71–74 / 64–71% on 8 / 12 / 16 segments, within 0–11 points of the designed port; weak on 24 (25–58%). With the port on 0.4 s after contact: 82–93% on 16, 58–75% on 24 (post hoc). (LOG 12-08 06:18, 07:22) |
| **Field port, tentacle** (`walk/tentfield.py`) | per segment a ring of 16 points; arrow (2/16) Σ a_k (cos θ_k, sin θ_k) read from the points' places, code "dip": (side × spot, 0); a hand-written port slice rewrites it clean | the touch: side (direction) and where (length, a 0.1 m spot) | works: 9 of 9 sender × receiver pairs; 16 segments 63–71% at once, 85–92% late; as the 2-number port on 8–16. A ring turned by 90° or 180° holds 0–4%: parts must share the frame. (LOG 12-08 10:35, 11:20) |
| **Density** (requirement, not a format; LOG 12-08 14:52, 15:09) | the link rule sums over neighbours (no division) in every trained volume; parts are fixed at 16 points per unit slice | a part is only valid at its trained point density and point places | shelf parts break at 2×, 3× or ½× density and with points moved 2–5% (relay, seek, 3 seeds); a mean over neighbours plus schooling at mixed density fixes the relay (100% followed ¾×–3×, 3/3; `library/density_school.py`, parts `relay_dens_norm_s*`, not on the shelf yet) |
| **Sphere input** (reviewer) | smooth spots about 1 wide | where the spot is | required: a one-point kick fails, because the point grid slows short waves. (REVIEW 12-07 19:35) |

## Operations (applied to a part, no retraining)

| Operation | What it does | Rests on |
|---|---|---|
| **Seam, half turn** (ribbon loops) | turns the chain signal over where it is placed; several seams multiply out (+1 per plain join, −1 per seam) | volumes trained with a seam: 6 volumes, 3 seeds per seam kind, any position and number of seams. Volumes trained without seams ignore them in about half the cases. (log/2026-12-07: 04:29 onward, 09:49 kit) |
| **Twist** (tree branch turned over, a mirror of the subtree) | NOT on that edge | read in 6/6 volumes (with the twists hidden: .085). Exact only as far as the tree part is. (12-07 17:56) |
| **Negated twin** (negate bias, input gains and answer weights) | same function with every activity sign-flipped | exact 3/3. Fixes some cross-part joins, not most (best of the two ≥ .9 in 6/182 pairs). (12-07 14:17 area) |
| **Reflect** (tentacle reach cell: angles negated, muscles swapped) | the same skill for the other side | used in the tentacle toy (`docs/tentacle/`). A mirror, like the twist. |

## Parts

| Part | In | Out | Exact at | Status |
|---|---|---|---|---|
| **Adder, open chain** (`board_add_*`, D = 1 point cloud) | bits a, b per slice | sum bit per slice; carry along the chain | 8 bits trained; in boards to 64 | ready with the labelled port (seeds 2, 3); seed 1 failed with the label term |
| **Subtractor, open chain** (`board_sub_*`) | bits a, b | difference bit; borrow along the chain | as the adder | as the adder |
| **Wrap adder / seamed loop** (`modadd_cyl_*`, `twistadd_*`) | bits on a loop | sum mod 2ⁿ − 1, or 2ⁿ + 1 with a seam | 8 trained, 128 tested | ready (3/3 per geometry) |
| **OR tree, curved** (reviewer, `ribbon/tree/treevol.py` TASK=or) | bits at 8 leaves | every node: OR of its leaves | 8 trained, 128 tested, 3/3 | ready (a flood of activity can do OR, so it is the easy case) |
| **AND/OR tree, labelled gates** (reviewer, TASK=andor) | bits at leaves + a gate label (AND/OR) per node | every node: its gate on its children | every node right at 8 inputs in 3/3; .93–.99 at 16 | near ready; not exact at 128 (.04 / .64 / .34) |
| **OR + twist tree** (`twisttree.py`, `PAIR=1 PHASE=1 UNIQ=1 DIR=0.25`) | bits at leaves; the circuit is the shape (twisted edges = NOT) | every node's value | 8 trained: every node right ≥ .95 in 5 of 9 seeds (.975–.995); best seed .97 at 16, .535 at 128 | **near ready with a screen**: the 3 failing seeds of 9 are one family (they lose "off" above the lowest level) and are already ≤ .59 on training trees at step 1,000 (passing seeds ≥ .81), so restart those; 5 of the 6 seeds that pass the screen are exact. Mirror-paired motif: a twist is an exact swap of point roles, and every volume learns partner = opposite phase (dual rail). No volume remembers its start (worst start within .03). (LOG 12-08 05:45; log/2026-12-07 21:57. Earlier arms, none exact: log/2026-12-07 17:56–21:16. Hand-built tree exact: 20:32.) |
| **Sphere, opposite point** (reviewer, `spherevol.py` TASK=anti) | one smooth spot | only the opposite spot on, held | shape: 40/40 at radius 2–8 (gets better with size). Trained: .98 / 1.00 / 1.00 at radius 2 | trained part ready at radius 2 only; fails at radius 3+ |
| **Sphere, halfway circle** (reviewer, TASK=meet) | two smooth spots | the circle equally far from both | trained: finds the whole circle (recall .95–.99) but twice too thick; with 2× tolerance 1.00 / .08 / .98 | not ready (precision, 1 seed sloppy) |
| **Lens, density-graded disc** (`vision/lens_screen.py`, shape) | a flat wave entering one side of the rim | a spot on the far rim, at the wave's direction + 180 deg | shape (hand wave rule, no training): within 0.9-2.4 deg at radius 3-8, spot 1.3-1.8x the rest of the far rim (even disc 1.03-1.35x); broad spot (0.31-0.42 of far-rim energy within +-20 deg); 24 directions per size (LOG 12-08 lens screen) | **component, shape only.** Not run with the volume's learned rule. Needs wave input, which the current world's eyes do not give |
| **Cone, tapered disc stack** (`vision/cone_screen.py`, shape) | a pulse into its base | a stronger pulse at its tip | shape (hand wave rule): tip signal 3-4x a cylinder's for the same input; gain over its own base only 1.1-1.3 (ideal horn 3-7); off-centre input reaches the tip at 0.54-0.99 of centred (LOG 12-08 cone screen) | **component, shape only.** Same caveats as the lens. **Exponential taper** (`TAPER=exp`) is better: tip 1.2-1.6x the linear cone's, up to 6x a cylinder's; gain over its base still 1.1-1.5 (LOG 12-08 exponential cone) |
| **Eye lamina, change per column** (`vision/gap.py` STAGE=lamina, `vision/runs/glam_s*`; density-averaged) | brightness per column of an eye ring | each column's own change (high-pass) | trained: correlation 0.93-0.96 at density 1, 0.94-0.97 at 2x and 3x, motion, bearing and flicker scenes, 3 of 3 seeds (s2-s4); 0.67-0.92 at ½x (LOG 12-08 16:25) | **ready at 1x-3x density**; weak at ½x |
| **Eye medulla, motion on the lamina** (`vision/gap.py` STAGE=medulla ARM=port, `vision/runs/gmed_port_s*_c13`; density-averaged, trained 1x-3x, on lamina glam_s2) | the lamina's columns, plus the same column's lamina read-out one tick late (relay port) | direction and speed of turning motion (dip code) | trained, direction right (N = 12): 0.75-0.88 at 1x, 0.89-0.95 at 2x, 0.92-0.93 at 3x; unseen bar 0.92-0.94; N = 6 / 32 at 1x 0.81-0.91 / 0.84-0.89; 4 of 4 seeds. **Chance at ½x** (never trained) (LOG 12-08 17:27) | near ready at 2x-3x; seed 6 weak at 1x (0.75). Hand-input ring under the same rule (`gref_s*`): 0.88-0.93 at 1x, 0.93-0.97 at 2x, also chance at ½x |
| **Clock = wave part in a ring** (`bug/bug.py` Clock) | a one-time kick (half sine, n ticks) | a steady sine, period 2n for a ring of n `invert` slices | exact (period 2n, amplitude ≈ 1, 3,000 ticks) at n = 9, 11, 13 for gait round-1 seeds 2, 3 | ready from round-1 parts; round-2 parts fail as clocks (LOG 12-08 07:30) |
| **Cord, relay** (`bug/cord.py`) | steer line at the head slice | each slice: previous slice's value, 1 tick later (steady values too) | followed at 24 slices 3/3; 96: .47 / .38 / .88 | ready to 24 segments |
| **Leg** (`bug/leg.py`) | wave y, steer s, own swing angle, own lift | swing and lift speed | walks ≥ its teacher 3/3 (4 segments) and on 3–8 segments untrained; right side = reflection | ready (judged by walking, not exactness) |
| **Seek** (`bug/seek.py`, v2 `_dark`) | 2 food eyes | steer line | RMSE .05–.07 to its teacher, 3/3; dark output .22–.28 (teacher .30) | ready; v1 (no dark training) under-turns in the dark |
| **Turing-machine tick** (`tm/tm.py`, counter that halts on overflow; one slice per tape cell) | each cell's code: symbol 0/1/blank + head none/carry/return/halted | the next code (one machine step) | trained on single ticks of 12-cell tapes; exact 20,000 ticks at 4–64 bits, soft or clean feedback, 9/9 seeds | **ready** (fixed table). Clocked: the volume is reset each tick and the tape is the read-out fed back. Noise-trained arms (b, c) exact at neuron noise .1 in 18/18; errors start at the head (LOG 12-08 07:39) |
| **Tape ribbon** (`tm/tmrib.py` PART=tape, V3) | per slice: write enable, write value (0/1/blank) | the stored symbol | 0 errors in 200 head-like writes, holds 16,000 steps, at 12 and 32 cells | **ready in 2 of 3 seeds** (seed 2 fails). Needs writes held through most of a phase and schooled on neighbouring writes (LOG 12-08 10:36) |
| **Head ribbon** (`tm/tmrib.py` PART=head) | per slice: symbol under it, clock (act/move), set code | head code (bump + state), write request | joined with a good tape: exact counter to 16,369 ticks, 64 bits | **1 of 3 seeds**; fragile to noise (exact at σ .02, not .05: phantom heads) (LOG 12-08 10:36) |
| **Tentacle touch → bend** (`walk/tentport.py`) | skin (16 points per segment) | muscle pair per joint, curling under the touched spot | 8 / 12 / 16 trained; 24 tested | **joined through the touch-spot port**, no glue, every seed pair works (9/9); about 6 points below the hand glue with the port on at once, above it with the port 0.4 s late (3 seeds per part). The reach-feel-grab volume (`tentglue.py`) is not ported yet. |
| **Tentacle touch skin** (`walk/tentskin.py`, `runs/tskin_<s>.pt`) | elastic-skin pressure, 4 points per side per skin cell; its own spacing | per skin cell a ring of 16 points whose arrow is (side × spot, 0); segments read it at their centres (hand-written interpolation) | trained at 2–3.33 cm spacing; any number of muscle segments | **ready at 2.5 cm, 3/3 seeds**: with the fine-tuned field-port bend cells it matches the designed field on 24 segments (63–82%) and 8 (45–58%), 4–7 points under it on 16, 8–12 under on 12. **Not ready at other spacings** (false touches; 1 of 3 seeds holds up at 1.25 cm) (LOG 12-08 14:44) |
| **Tentacle drum skin** (`walk/tentskin_drum.py`, `runs/tskindrum_<s>.pt`) | each skin cell's own 8 pressure points (end of press) | (pressed q, side) per cell, spread by the chain's heat kernel (eigen decomposition, links in metres) into the field-port arrow | trained at 2.5 cm; any spacing 1.25–8 cm; any number of segments | **ready, 3/3 seeds**: within 4 points of its own 2.5 cm score at every spacing (16 seg 79–87%, 24 seg 60–79% at once; 24 late 90–95%) (LOG 12-08 15:13) |

## Boards built

- **The bug** (`bug/bug.py`, LOG 2026-12-08 07:30): clock ring → wave chain (two pieces through gait.py's port) and eyes → seek → cord; per segment, wave and cord slices → leg part and its reflection. Eats 12.9–15.0 food per minute at 4 segments (hand-rule twin 13.8, walkers 0.7), 8.2–9.5 at 8 segments untrained (hand rules 7.7); 3 seed-matched bugs, 30 worlds.
- **The bug from the part library** (`library/`, LOG 2026-12-08 10:34, 12:09, 12:41): every part trained once against the field port and kept on a shelf (`python library/lib.py`); a creature is a spec of parts and seeds (`library/compose.py`). Ready on the shelf: wave invert s2, s3; cord relay s1–s3; seek v3 s1–s3; leg s3 (1 of 6). With every part from the library except the legs: 15.6 food per minute at 4 segments (8 random seed mixes × 10 worlds); with library legs too: 7.1. The leg school is the weak one. Every port join costs one tick, and a part's bar must count it.

## First boards to try

0. **Done (12-08):** tape ribbon ⇄ head ribbon, wired slice to slice, nothing reset: an exact Turing machine (counter, 12 bits to the halt) in 2 of 9 pairs, exactly the pairs whose parts pass alone.
0. **Done (12-08):** Turing-machine tick → every cell's halted flag → OR tree root as a halt light, no retraining: exact in 108/108 (9 machines × 3 tree seeds × 4 sizes).
1. **The tentacle:** touch part → standard port → bend part; parts from different seeds swapped at random. **Done 2026-12-08** (touch-spot port, 9 of 9 pairs work; LOG 12-08 07:22).
2. **Mixed shapes:** sphere "halfway circle" → a converter (is this point lit?) → a bit at a tree leaf; the tree does logic on several such answers.

## Judgment parts (heuristic use; owner 2026-12-07 21:22: "maybe the tree will still be useful in the future for a more heuristic operation")

Exact parts are for things that must be right. Judgment parts pool, detect and commit, and their datasheet says **how they err**: which way, how often, how sticky, how sure.

| Part | Heuristic use | How it errs (measured) |
|---|---|---|
| **OR + twist tree** (`twisttree.py`) | pooling many senses into "something is there", e.g. danger | leans to **false alarms**: almost every error is "on" where "off" is right (root both-off error .26–.86 by arm; misses ≤ .17); node accuracy .97–.99 up to 128 inputs (curved; flat .51–.80) (LOG 12-07 17:56–21:16) |
| same, trained **without** the worst-start term | a **sticky choice**: keeps part of its earlier state, so it does not dither | started in the wrong phase, about 20% of nodes keep the start; trained **with** `UNIQ=1` it answers fresh (LOG 12-07 21:16). Stickiness is a dial set by training, not a fixed flaw. |
| readout margin (any tree) | **confidence**: how sure, not just on/off | margins shrink with height where "off" fades (LOG 12-07 19:08); not yet calibrated |
| **sphere halfway circle** | coarse "is this point between A and B" | finds the whole circle (recall .95–.99) but twice too thick (REVIEW 12-07 20:55) |

Not yet done for any of them: a calibrated error profile (false-alarm and miss rates against input density, stickiness against how long the previous state lasted).
