# Where a newborn wants to go, read off its genome

All 1,000 [births](../frankenbolt-births/README.md) rolled off toward 323°. That heading can be written down before birth, in closed form, from the body the genome grows. The law below matched the live brain (`pandora/rings.mjs`, LLMs off, rings on) to 0.00004° in every body tried, and it let Mendel write a heading into a body before it was born (12 of 12 within 0.00003°). Toy: [Where does a newborn want to go?](../docs/frankenbolt/heading.html). Code: [`mendel/heading.py`](../mendel/heading.py).

## The law

The T1 tissue (genome word `cloud`) has 48 points and about 107 springs. A spring has no direction in the body: the bonds are built undirected (`volumes/material.py`, "never depend on handedness") and stored as (lower number, higher number). The brain's readout (`volumes/curious.mjs`) turns spring *k* into a unit arrow a_k from its lower-numbered point to its higher-numbered point and adds the arrows weighted by each spring's bend b_k. That sum is the motor input.

A still newborn feels no light change, no motion and no port except the ring port. Every spring is pushed toward the same bend, 1, plus the ring port's single constant contact r (0.04 on one spring). The bends follow

b ← J b + (1−ρ)(1 + r),  J = ρ((1−m) I + m M),  ρ = e^(−dt/recovery),  m = 1 − e^(−dt·diffusion)

where M averages a spring with the springs at its two ends (rows sum to 1, so M1 = 1). Therefore:

| moment | heading = direction of |
|---|---|
| first step | Aᵀ(1 + r) |
| settled | Aᵀ K (1 + r),  K = [I + κ(I − M)]⁻¹,  κ = ρm/(1−ρ) = 0.964 |
| no ring contact (both) | **S = Σ_k a_k** |

S can also be written over points: S = Σ_p w_p x_p, with w_p = (springs to lower-numbered points) − (springs to higher-numbered points), each counted as 1/length. High numbers pull, low numbers push. The genome words recovery, diffusion and drive cannot move the direction; they only change how fast the bends get there. The command adds one more step: the frozen arrow part (`fly_field_adder`) bends the arrow by up to a few degrees, and running its weights on the predicted arrows reproduces the command.

For cloud 1: S = (10.333, 7.701), |S| = 12.89 out of 62 if every arrow lined up (order 0.21). Bare heading 323.303°; with the ring contact 323.273° first, 323.264° settled; through the part 323.387° first, 323.272° settled. These are exactly the births' numbers.

Where does S come from in cloud 1? The 16 inner cells are points 16 to 31 and their numbers run roughly along the body (correlation 0.5 with x and y). The 43 cell-to-cell springs carry 89% of S; the 64 cell-to-port springs mostly cancel. Only 3.3% of random readings of the same springs (coin flip per spring, 20,000 draws) give |S| ≥ 12.89. Clouds 2 and 3 are less ordered (|S| 7.5 and 10.0; 29% and 12% of random readings reach them).

## How strongly it holds

- **Against microscopic differences.** Bends starting uniform in ±ε move the first input heading by sd = ε/√3 · |Jᵀ A n⊥| / |S₁|: 3.7·10⁻⁵° for the births (ε = 10⁻⁶; the births measured 3.9·10⁻⁵° on the command). It scales as 1/|S|.
- **Against experience.** Rolling at velocity v for n steps habituates spring k to t_k = f_k(1 − (q e_k)ⁿ), with e_k = exp(−dt·h·p·max(0, tanh(a_k·v/drive))), f_k = (1−e_k)/(1−q e_k), q = e^(−dt/renewal). The heading is the direction of Aᵀ K (1 + r − t): it turns away from where the body went. The memory's pull relative to birth, |AᵀKt| / |AᵀK1|, after 4 s at 5 cm/s is 0.45 to 1.26 for cloud 1 depending on direction, 0.79 to 1.67 for cloud 2 and 0.61 to 1.38 for cloud 3. Above 1, experience outweighs birth.
- **Return.** In stillness t fades as qʲ, a 3-second time constant (renewal_s). The exact solution, bends included, is b_j = Jʲ b₀ + (1−ρʲ)1 − (1−ρ) q (qʲI − Jʲ)(qI − J)⁻¹ t. The newborn heading is where the body returns to; only the ring memory keeps a lasting trace (about +1.2° at 20 s in the births).
- **Urge.** The same vector sets whether the newborn moves at all: with |AᵀK(1+r)| below about 0.12 the part's output stays under the motor threshold (0.005) and it stays still.

## Checks against the live brain

Development (`python -m mendel.heading run OUT`, [development.json](development.json)), built while writing the tool, so not pre-registered: 20 bodies (clouds 1-3; cloud 1 with slow/fast recovery, no/strong diffusion, double drive; 12 coin-flip readings), 20 births each (seeds 20261216+), plus one ring-cut birth each.

| check | worst error |
|---|---:|
| first input heading, law vs live mean | 0.00004° |
| command heading first and settled (law + part) | 0.00004° |
| input sd at birth, law vs live (20 births) | within ×0.6 to ×1.4 |
| heading while rolling and fading back, exact form, 3 clouds × 8 directions, rings cut | 10⁻¹¹° |
| same, quasi-static form Aᵀ K(1−t) (ignores bend lag) | 0.4° while rolling; up to 41° at 1 s of stillness when the heading swings fast |

Pre-registered test ([prediction](../log/2026-12-16/2122-predicting-a-newborn-s-heading-from-its-genome.md), `python -m mendel.heading fresh OUT`, [fresh.json](fresh.json)): fresh seeds 31122026+, 50 births per body.

| arm | births | result |
|---|---:|---|
| 12 bodies with a heading written in (each spring read so its arrow points along 0/90/180/270°, clouds 1-3) | 600 | input mean within 0.000003°, every command within 0.00004° of the prediction; noise sd 1.1-1.3·10⁻⁵° as predicted. Held. Toward 0 and toward 180 are exact mirrors, so these are 6 independent bodies. Written headings land within 12° of the target, as predicted (the sideways parts of the arrows do not cancel). |
| 3 balanced bodies (arrows nearly cancel, \|S\| 0.06-0.11), ε = 10⁻³ | 150 | **Prediction failed.** I predicted scatter (sd 3.7-9.5°). Clouds 1 and 2 never moved in 2 s (0 of 100). Cloud 3 moved at step 19 in all 50, all to 193.1-193.2° (sd 0.002°), along the ring contact; the command law predicted 193.17°. |

The failure taught the urge law above: a body without built-in polarity does not choose at random, it does not choose at all. The noise had faded long before the arrow grew large enough to move the body.

## What this means for cognition

A preference before any experience is real here, but it does not live in the body's shape or in any gene that names a direction. It lives in the order in which the body's points were numbered. Development wrote that order (the compiled part numbers its inner cells along the strip) and the readout gave each undirected spring a direction from it. The same tissue read in another order wants something else. In animals, the order of growth also leaves a polarity (which end formed first); here it is visible as one sum.

Wanting to go somewhere and wanting to go at all are one quantity: the direction of S is where, its size is how much. A perfectly balanced newborn has no first choice, and noise does not supply one, because stillness lets noise fade before anything acts. A small constant asymmetry (the ring port's availability contact) decides instead.

Experience can outweigh the inborn pull within seconds, then fades back to it with the trace's own time constant. The inborn heading is the place the empty mind returns to, and the law gives Mendel a way to choose it on purpose.

The owner reads this locked angle as a feature, not a bug (2026-12-16): the critters already showed it as a favourite route around a wall, and two mirrored lobes tame it in [frankenbolt-lobes](../frankenbolt-lobes/README.md) by letting two pulls cancel (each lobe at 10 mm/s, the ball at 0.4 mm/s, the same quiet as the balanced bodies here).

## Reproduce

```
python -m mendel.heading law                 # the birth law for cloud 1
python -m mendel.heading predict             # predictions for the designed and balanced bodies
python -m mendel.heading run OUT             # development checks against live births
python -m mendel.heading fresh OUT           # the pre-registered test
python -m mendel.heading page                # docs/frankenbolt/heading-data.js
node docs/frankenbolt/heading-check.cjs      # the toy's law against Python's numbers
```

Note: `mendel.frankenbolt.grow` currently fails on main (the `frankenbolt` dialect is missing from `genome/words.json`, and `FieldRunner.kernel` shadows `Tissue.kernel`), so `mendel/heading.py` repeats the growth steps; cloud 1 reproduces `frankenbolt-roam/board.json`'s bonds and the births' first command exactly. See the [debt item](../debt/tech/2026-12-16-mendel-cannot-grow-the-t1-body-on-main.md).
